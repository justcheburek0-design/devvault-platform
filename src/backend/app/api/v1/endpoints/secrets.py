"""Secret management endpoints."""
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db
from app.models import User
from app.schemas.secret import (
    SecretCreate, SecretUpdate, SecretResponse, SecretListResponse,
    SecretBulkCreate, SecretVersionResponse, SecretRollbackRequest
)
from app.services import (
    create_secret, get_secret, update_secret, delete_secret,
    list_secrets, bulk_import_secrets, get_secret_versions,
    rollback_secret, export_secrets, check_expiring_secrets,
    check_rotation_needed
)
from app.api import get_current_active_user

router = APIRouter()


@router.get("/", response_model=SecretListResponse)
async def list_all_secrets(
    environment_id: str = Query(...),
    search: str = Query(None),
    tags: str = Query(None),
    page: int = Query(1, ge=1),
    page_size: int = Query(50, ge=1, le=200),
    show_deleted: bool = Query(False),
    current_user: User = Depends(get_current_active_user),
    db: AsyncSession = Depends(get_db),
):
    """List secrets in an environment."""
    items, total = await list_secrets(
        db, environment_id, search=search, tags=tags,
        page=page, page_size=page_size, show_deleted=show_deleted
    )
    return SecretListResponse(
        total=total,
        page=page,
        page_size=page_size,
        items=[SecretResponse(**item) for item in items],
        has_next=page * page_size < total,
        has_prev=page > 1,
    )


@router.post("/", response_model=SecretResponse, status_code=201)
async def create_new_secret(
    data: SecretCreate,
    current_user: User = Depends(get_current_active_user),
    db: AsyncSession = Depends(get_db),
):
    """Create a new secret."""
    secret = await create_secret(
        db=db,
        environment_id=data.environment_id,
        key=data.key,
        value=data.value,
        user_id=current_user.id,
        description=data.description,
        is_masked=data.is_masked,
        tags=data.tags,
        rotation_days=data.rotation_days,
        expires_at=data.expires_at,
    )
    return await get_secret(db, secret.id, reveal=False)


@router.get("/{secret_id}")
async def get_secret_detail(
    secret_id: str,
    reveal: bool = Query(False, description="Decrypt and reveal the secret value"),
    current_user: User = Depends(get_current_active_user),
    db: AsyncSession = Depends(get_db),
):
    """Get a secret by ID."""
    result = await get_secret(db, secret_id, reveal=reveal)
    if not result:
        raise HTTPException(status_code=404, detail="Secret not found")
    return result


@router.put("/{secret_id}")
async def update_secret_value(
    secret_id: str,
    data: SecretUpdate,
    current_user: User = Depends(get_current_active_user),
    db: AsyncSession = Depends(get_db),
):
    """Update a secret (creates version history)."""
    await update_secret(db, secret_id, data.model_dump(exclude_unset=True), current_user.id)
    return await get_secret(db, secret_id, reveal=False)


@router.delete("/{secret_id}", status_code=204)
async def delete_secret_endpoint(
    secret_id: str,
    current_user: User = Depends(get_current_active_user),
    db: AsyncSession = Depends(get_db),
):
    """Soft-delete a secret."""
    await delete_secret(db, secret_id)
    return None


@router.post("/bulk-import")
async def bulk_import(
    data: SecretBulkCreate,
    current_user: User = Depends(get_current_active_user),
    db: AsyncSession = Depends(get_db),
):
    """Bulk import secrets from a list."""
    secrets = [item.model_dump() for item in data.secrets]
    created = await bulk_import_secrets(db, data.environment_id, secrets, current_user.id)
    return {"imported": len(created), "total": len(data.secrets)}


@router.get("/{secret_id}/versions")
async def list_secret_versions(
    secret_id: str,
    current_user: User = Depends(get_current_active_user),
    db: AsyncSession = Depends(get_db),
):
    """Get version history for a secret."""
    versions = await get_secret_versions(db, secret_id)
    return {
        "total": len(versions),
        "items": [SecretVersionResponse.model_validate(v) for v in versions],
    }


@router.post("/{secret_id}/rollback")
async def rollback_secret_version(
    secret_id: str,
    data: SecretRollbackRequest,
    current_user: User = Depends(get_current_active_user),
    db: AsyncSession = Depends(get_db),
):
    """Rollback a secret to a previous version."""
    secret = await rollback_secret(db, secret_id, data.version_number, current_user.id)
    return await get_secret(db, secret.id, reveal=False)


@router.get("/export/{environment_id}")
async def export_env_secrets(
    environment_id: str,
    format: str = Query("env", regex=r"^(env|json|yaml|dotenv)$"),
    current_user: User = Depends(get_current_active_user),
    db: AsyncSession = Depends(get_db),
):
    """Export secrets in various formats."""
    content = await export_secrets(db, environment_id, format)
    from fastapi.responses import PlainTextResponse
    return PlainTextResponse(content=content)


@router.get("/notifications/expiring")
async def get_expiring_secrets(
    days: int = Query(14, ge=1, le=365),
    current_user: User = Depends(get_current_active_user),
    db: AsyncSession = Depends(get_db),
):
    """Get secrets expiring within N days."""
    return {"items": await check_expiring_secrets(db, days)}


@router.get("/notifications/rotation")
async def get_rotation_needed(
    warning_days: int = Query(14, ge=1, le=365),
    current_user: User = Depends(get_current_active_user),
    db: AsyncSession = Depends(get_db),
):
    """Get secrets needing rotation."""
    return {"items": await check_rotation_needed(db, warning_days)}
