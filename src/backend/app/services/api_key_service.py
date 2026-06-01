"""API Key management service."""
import hashlib
import secrets
from datetime import datetime
from typing import Optional
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from fastapi import HTTPException

from app.models import APIKey


def generate_api_key() -> str:
    """Generate a new API key."""
    return f"dv_{secrets.token_urlsafe(32)}"


def hash_api_key(key: str) -> str:
    """Hash an API key for storage."""
    return hashlib.sha256(key.encode()).hexdigest()


def get_key_prefix(key: str) -> str:
    """Get the first 12 chars of the key for display."""
    return key[:12]


async def create_api_key(
    db: AsyncSession,
    user_id: str,
    name: str,
    scopes: str = "read",
    environment_id: Optional[str] = None,
    expires_at: Optional[datetime] = None,
) -> tuple[APIKey, str]:
    """Create a new API key. Returns (api_key_obj, raw_key)."""
    raw_key = generate_api_key()
    key_hash = hash_api_key(raw_key)

    api_key = APIKey(
        user_id=user_id,
        name=name,
        key_hash=key_hash,
        key_prefix=get_key_prefix(raw_key),
        scopes=scopes,
        environment_id=environment_id,
        expires_at=expires_at,
    )
    db.add(api_key)
    await db.flush()
    await db.refresh(api_key)
    return api_key, raw_key


async def validate_api_key(
    db: AsyncSession, raw_key: str
) -> Optional[APIKey]:
    """Validate an API key and return the key object."""
    key_hash = hash_api_key(raw_key)
    result = await db.execute(
        select(APIKey).where(
            APIKey.key_hash == key_hash,
            APIKey.is_active == True,
        )
    )
    api_key = result.scalar_one_or_none()
    if not api_key:
        return None

    # Check expiration
    if api_key.expires_at and api_key.expires_at < datetime.utcnow():
        return None

    # Update last used
    api_key.last_used_at = datetime.utcnow()
    await db.flush()
    return api_key


async def list_user_api_keys(
    db: AsyncSession, user_id: str
) -> list[APIKey]:
    result = await db.execute(
        select(APIKey).where(APIKey.user_id == user_id).order_by(APIKey.created_at.desc())
    )
    return list(result.scalars().all())


async def revoke_api_key(
    db: AsyncSession, api_key_id: str, user_id: str
) -> bool:
    result = await db.execute(
        select(APIKey).where(APIKey.id == api_key_id, APIKey.user_id == user_id)
    )
    api_key = result.scalar_one_or_none()
    if not api_key:
        raise HTTPException(status_code=404, detail="API key not found")

    api_key.is_active = False
    await db.flush()
    return True
