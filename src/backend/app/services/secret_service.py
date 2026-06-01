"""Secret management service with encryption."""
import os
import hashlib
from datetime import datetime
from typing import Optional
from sqlalchemy import select, func
from sqlalchemy.ext.asyncio import AsyncSession
from fastapi import HTTPException, status

from app.models import Secret, SecretVersion, Environment
from app.core.encryption import EncryptionService
from app.core.settings import settings


def get_encryption_service() -> EncryptionService:
    return EncryptionService(settings.ENCRYPTION_KEY)


async def create_secret(
    db: AsyncSession,
    environment_id: str,
    key: str,
    value: str,
    user_id: str,
    description: Optional[str] = None,
    is_masked: bool = True,
    tags: Optional[str] = None,
    rotation_days: Optional[int] = None,
    expires_at: Optional[datetime] = None,
) -> Secret:
    """Create a new encrypted secret."""
    # Check key uniqueness
    existing = await db.execute(
        select(Secret).where(
            Secret.environment_id == environment_id,
            Secret.key == key,
            Secret.is_deleted == False,
        )
    )
    if existing.scalar_one_or_none():
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=f"Secret with key '{key}' already exists in this environment"
        )

    enc = get_encryption_service()
    encrypted_value = enc.encrypt(value)
    value_hash = hashlib.sha256(value.encode()).hexdigest()

    secret = Secret(
        environment_id=environment_id,
        key=key,
        encrypted_value=encrypted_value,
        value_hash=value_hash,
        description=description,
        is_masked=is_masked,
        tags=tags,
        rotation_days=rotation_days,
        last_rotated_at=datetime.utcnow(),
        expires_at=expires_at,
        created_by=user_id,
        updated_by=user_id,
    )
    db.add(secret)
    await db.flush()
    await db.refresh(secret)
    return secret


async def get_secret(
    db: AsyncSession,
    secret_id: str,
    reveal: bool = False,
) -> Optional[dict]:
    """Get a secret, optionally revealing its value."""
    result = await db.execute(select(Secret).where(Secret.id == secret_id))
    secret = result.scalar_one_or_none()
    if not secret:
        return None

    data = {
        "id": secret.id,
        "environment_id": secret.environment_id,
        "key": secret.key,
        "description": secret.description,
        "is_masked": secret.is_masked,
        "tags": secret.tags,
        "rotation_days": secret.rotation_days,
        "last_rotated_at": secret.last_rotated_at,
        "expires_at": secret.expires_at,
        "is_deleted": secret.is_deleted,
        "created_at": secret.created_at,
        "updated_at": secret.updated_at,
        "created_by": secret.created_by,
        "updated_by": secret.updated_by,
    }

    if reveal:
        enc = get_encryption_service()
        try:
            data["value"] = enc.decrypt(secret.encrypted_value)
        except Exception:
            data["value"] = "[decryption error]"
        data["value_hint"] = None
    else:
        data["value"] = None
        data["value_hint"] = _get_value_hint(secret.encrypted_value)

    # Version count
    vc = await db.execute(
        select(func.count(SecretVersion.id)).where(SecretVersion.secret_id == secret_id)
    )
    data["version_count"] = vc.scalar()

    return data


def _get_value_hint(encrypted_value: str) -> str:
    """Generate a masked hint for the secret value."""
    try:
        enc = get_encryption_service()
        raw = enc.decrypt(encrypted_value)
        if len(raw) <= 4:
            return "****"
        return raw[:2] + "*" * min(len(raw) - 2, 8) + raw[-2:]
    except Exception:
        return "••••••••"


async def update_secret(
    db: AsyncSession,
    secret_id: str,
    data: dict,
    user_id: str,
) -> Secret:
    """Update a secret, creating a version history entry."""
    result = await db.execute(select(Secret).where(Secret.id == secret_id))
    secret = result.scalar_one_or_none()
    if not secret:
        raise HTTPException(status_code=404, detail="Secret not found")

    # Create version history entry before modifying
    enc = get_encryption_service()
    version_count = await db.execute(
        select(func.count(SecretVersion.id)).where(SecretVersion.secret_id == secret_id)
    )
    ver = SecretVersion(
        secret_id=secret_id,
        version_number=version_count.scalar() + 1,
        encrypted_value=secret.encrypted_value,
        change_reason=data.get("change_reason", "Updated via API"),
        created_by=user_id,
    )
    db.add(ver)

    # Update fields
    if "key" in data and data["key"] != secret.key:
        # Check new key uniqueness
        existing = await db.execute(
            select(Secret).where(
                Secret.environment_id == secret.environment_id,
                Secret.key == data["key"],
                Secret.id != secret_id,
                Secret.is_deleted == False,
            )
        )
        if existing.scalar_one_or_none():
            raise HTTPException(status_code=409, detail="Secret key already in use")
        secret.key = data["key"]

    if "value" in data and data["value"] is not None:
        secret.encrypted_value = enc.encrypt(data["value"])
        secret.value_hash = hashlib.sha256(data["value"].encode()).hexdigest()
        secret.last_rotated_at = datetime.utcnow()

    for field in ["description", "is_masked", "tags", "rotation_days", "expires_at"]:
        if field in data and data[field] is not None:
            setattr(secret, field, data[field])

    secret.updated_by = user_id
    secret.updated_at = datetime.utcnow()

    await db.flush()
    await db.refresh(secret)
    return secret


async def delete_secret(db: AsyncSession, secret_id: str) -> bool:
    """Soft-delete a secret."""
    result = await db.execute(select(Secret).where(Secret.id == secret_id))
    secret = result.scalar_one_or_none()
    if not secret:
        raise HTTPException(status_code=404, detail="Secret not found")

    secret.is_deleted = True
    secret.updated_at = datetime.utcnow()
    await db.flush()
    return True


async def list_secrets(
    db: AsyncSession,
    environment_id: str,
    search: Optional[str] = None,
    tags: Optional[str] = None,
    page: int = 1,
    page_size: int = 50,
    show_deleted: bool = False,
) -> tuple[list[dict], int]:
    """List secrets in an environment with filtering and pagination."""
    query = select(Secret).where(Secret.environment_id == environment_id)
    count_query = select(func.count(Secret.id)).where(Secret.environment_id == environment_id)

    if not show_deleted:
        query = query.where(Secret.is_deleted == False)
        count_query = count_query.where(Secret.is_deleted == False)

    if search:
        f = f"%{search}%"
        query = query.where(Secret.key.ilike(f) | Secret.description.ilike(f))
        count_query = count_query.where(Secret.key.ilike(f) | Secret.description.ilike(f))

    if tags:
        tag_list = [t.strip() for t in tags.split(",")]
        tag_filters = [Secret.tags.ilike(f"%{t}%") for t in tag_list]
        from sqlalchemy import or_
        query = query.where(or_(*tag_filters))
        count_query = count_query.where(or_(*tag_filters))

    total_result = await db.execute(count_query)
    total = total_result.scalar()

    query = query.order_by(Secret.key)
    query = query.offset((page - 1) * page_size).limit(page_size)
    result = await db.execute(query)
    secrets = list(result.scalars().all())

    items = []
    for s in secrets:
        items.append({
            "id": s.id,
            "environment_id": s.environment_id,
            "key": s.key,
            "value": None,
            "value_hint": _get_value_hint(s.encrypted_value),
            "description": s.description,
            "is_masked": s.is_masked,
            "tags": s.tags,
            "rotation_days": s.rotation_days,
            "last_rotated_at": s.last_rotated_at,
            "expires_at": s.expires_at,
            "is_deleted": s.is_deleted,
            "created_at": s.created_at,
            "updated_at": s.updated_at,
            "created_by": s.created_by,
            "updated_by": s.updated_by,
        })

    return items, total


async def bulk_import_secrets(
    db: AsyncSession,
    environment_id: str,
    secrets_data: list[dict],
    user_id: str,
) -> list[Secret]:
    """Bulk import secrets."""
    created = []
    for item in secrets_data:
        try:
            secret = await create_secret(
                db=db,
                environment_id=environment_id,
                key=item["key"],
                value=item["value"],
                user_id=user_id,
                description=item.get("description"),
                is_masked=item.get("is_masked", True),
                tags=item.get("tags"),
            )
            created.append(secret)
        except HTTPException:
            # Skip duplicates
            pass
    return created


async def get_secret_versions(
    db: AsyncSession, secret_id: str
) -> list[SecretVersion]:
    result = await db.execute(
        select(SecretVersion)
        .where(SecretVersion.secret_id == secret_id)
        .order_by(SecretVersion.version_number.desc())
    )
    return list(result.scalars().all())


async def rollback_secret(
    db: AsyncSession, secret_id: str, version_number: int, user_id: str
) -> Secret:
    """Rollback a secret to a previous version."""
    result = await db.execute(
        select(SecretVersion).where(
            SecretVersion.secret_id == secret_id,
            SecretVersion.version_number == version_number,
        )
    )
    version = result.scalar_one_or_none()
    if not version:
        raise HTTPException(status_code=404, detail="Version not found")

    secret = await db.get(Secret, secret_id)
    if not secret:
        raise HTTPException(status_code=404, detail="Secret not found")

    # Save current as version
    current_versions = await get_secret_versions(db, secret_id)
    new_ver = SecretVersion(
        secret_id=secret_id,
        version_number=len(current_versions) + 1,
        encrypted_value=secret.encrypted_value,
        change_reason=f"Pre-rollback to v{version_number}",
        created_by=user_id,
    )
    db.add(new_ver)

    # Restore from version
    secret.encrypted_value = version.encrypted_value
    secret.updated_by = user_id
    secret.updated_at = datetime.utcnow()

    await db.flush()
    await db.refresh(secret)
    return secret


async def export_secrets(
    db: AsyncSession, environment_id: str, fmt: str = "env"
) -> str:
    """Export secrets in various formats."""
    result = await db.execute(
        select(Secret).where(
            Secret.environment_id == environment_id,
            Secret.is_deleted == False,
        ).order_by(Secret.key)
    )
    secrets = list(result.scalars().all())
    enc = get_encryption_service()

    lines = []
    if fmt == "env" or fmt == "dotenv":
        for s in secrets:
            try:
                val = enc.decrypt(s.encrypted_value)
                lines.append(f"{s.key}={val}")
            except Exception:
                lines.append(f"{s.key}=[encryption_error]")
        return "\n".join(lines)
    elif fmt == "json":
        import json
        data = {}
        for s in secrets:
            try:
                data[s.key] = enc.decrypt(s.encrypted_value)
            except Exception:
                data[s.key] = "[encryption_error]"
        return json.dumps(data, indent=2)
    elif fmt == "yaml":
        for s in secrets:
            try:
                val = enc.decrypt(s.encrypted_value)
                lines.append(f"{s.key}: {val}")
            except Exception:
                lines.append(f"{s.key}: '[encryption_error]'")
        return "\n".join(lines)
    else:
        raise HTTPException(status_code=400, detail=f"Unsupported format: {fmt}")


async def check_expiring_secrets(
    db: AsyncSession, days: int = 14
) -> list[dict]:
    """Find secrets expiring within N days."""
    from datetime import timedelta
    cutoff = datetime.utcnow() + timedelta(days=days)
    now = datetime.utcnow()

    result = await db.execute(
        select(Secret).where(
            Secret.expires_at.isnot(None),
            Secret.expires_at <= cutoff,
            Secret.expires_at > now,
            Secret.is_deleted == False,
        )
    )
    secrets = list(result.scalars().all())
    return [{"id": s.id, "key": s.key, "expires_at": s.expires_at} for s in secrets]


async def check_rotation_needed(
    db: AsyncSession, warning_days: int = 14
) -> list[dict]:
    """Find secrets that need rotation soon."""
    from datetime import timedelta
    cutoff = datetime.utcnow() - timedelta(days=warning_days)

    result = await db.execute(
        select(Secret).where(
            Secret.rotation_days.isnot(None),
            Secret.last_rotated_at <= cutoff,
            Secret.is_deleted == False,
        )
    )
    secrets = list(result.scalars().all())
    return [{"id": s.id, "key": s.key, "last_rotated": s.last_rotated_at, "rotation_days": s.rotation_days} for s in secrets]
