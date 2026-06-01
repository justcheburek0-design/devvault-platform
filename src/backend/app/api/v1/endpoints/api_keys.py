"""API Key endpoints."""
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db
from app.models import User
from app.schemas.api_key import APIKeyCreate, APIKeyResponse, APIKeyWithSecret
from app.services import create_api_key, list_user_api_keys, revoke_api_key
from app.api import get_current_active_user

router = APIRouter()


@router.get("/")
async def list_api_keys(
    current_user: User = Depends(get_current_active_user),
    db: AsyncSession = Depends(get_db),
):
    """List user's API keys."""
    keys = await list_user_api_keys(db, current_user.id)
    return {"total": len(keys), "items": [APIKeyResponse.model_validate(k) for k in keys]}


@router.post("/", response_model=APIKeyWithSecret, status_code=201)
async def create_new_api_key(
    data: APIKeyCreate,
    current_user: User = Depends(get_current_active_user),
    db: AsyncSession = Depends(get_db),
):
    """Create a new API key. This is the only time the full key is shown."""
    api_key_obj, raw_key = await create_api_key(
        db, current_user.id, data.name,
        scopes=data.scopes,
        environment_id=data.environment_id,
        expires_at=data.expires_at,
    )
    response = APIKeyWithSecret.model_validate(api_key_obj)
    response.api_key = raw_key
    return response


@router.delete("/{api_key_id}", status_code=204)
async def revoke_api_key_endpoint(
    api_key_id: str,
    current_user: User = Depends(get_current_active_user),
    db: AsyncSession = Depends(get_db),
):
    """Revoke (deactivate) an API key."""
    await revoke_api_key(db, api_key_id, current_user.id)
    return None
