"""Folder endpoints."""
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db
from app.models import User, SecretFolder
from app.schemas.folder import FolderCreate, FolderUpdate, FolderResponse
from sqlalchemy import select

from app.api import get_current_active_user

router = APIRouter()


@router.get("/environment/{env_id}")
async def list_folders(
    env_id: str,
    current_user: User = Depends(get_current_active_user),
    db: AsyncSession = Depends(get_db),
):
    """List folders in an environment."""
    result = await db.execute(
        select(SecretFolder).where(
            SecretFolder.environment_id == env_id,
            SecretFolder.parent_id.is_(None),
        ).order_by(SecretFolder.sort_order)
    )
    folders = list(result.scalars().all())
    return {"total": len(folders), "items": [FolderResponse.model_validate(f) for f in folders]}


@router.post("/", response_model=FolderResponse, status_code=201)
async def create_folder(
    data: FolderCreate,
    current_user: User = Depends(get_current_active_user),
    db: AsyncSession = Depends(get_db),
):
    """Create a new folder."""
    folder = SecretFolder(
        environment_id=data.environment_id,
        name=data.name,
        parent_id=data.parent_id,
        sort_order=data.sort_order,
    )
    db.add(folder)
    await db.flush()
    await db.refresh(folder)
    return folder


@router.put("/{folder_id}", response_model=FolderResponse)
async def update_folder(
    folder_id: str,
    data: FolderUpdate,
    current_user: User = Depends(get_current_active_user),
    db: AsyncSession = Depends(get_db),
):
    """Update a folder."""
    folder = await db.get(SecretFolder, folder_id)
    if not folder:
        raise HTTPException(status_code=404, detail="Folder not found")

    for field in ["name", "parent_id", "sort_order"]:
        if hasattr(data, field) and getattr(data, field) is not None:
            setattr(folder, field, getattr(data, field))

    await db.flush()
    await db.refresh(folder)
    return folder


@router.delete("/{folder_id}", status_code=204)
async def delete_folder(
    folder_id: str,
    current_user: User = Depends(get_current_active_user),
    db: AsyncSession = Depends(get_db),
):
    """Delete a folder."""
    folder = await db.get(SecretFolder, folder_id)
    if not folder:
        raise HTTPException(status_code=404, detail="Folder not found")
    await db.delete(folder)
    return None
