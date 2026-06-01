"""Environment endpoints."""
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db
from app.models import User
from app.schemas.environment import (
    EnvironmentCreate, EnvironmentUpdate, EnvironmentResponse, EnvironmentListResponse
)
from app.services import (
    create_environment, get_environment, list_project_environments,
    update_environment, delete_environment
)
from app.api import get_current_active_user

router = APIRouter()


@router.get("/project/{project_id}", response_model=EnvironmentListResponse)
async def list_environments(
    project_id: str,
    current_user: User = Depends(get_current_active_user),
    db: AsyncSession = Depends(get_db),
):
    """List environments in a project."""
    envs = await list_project_environments(db, project_id)
    return EnvironmentListResponse(
        total=len(envs),
        page=1,
        page_size=len(envs),
        items=[EnvironmentResponse.model_validate(e) for e in envs],
        has_next=False,
        has_prev=False,
    )


@router.post("/", response_model=EnvironmentResponse, status_code=201)
async def create_env(
    data: EnvironmentCreate,
    current_user: User = Depends(get_current_active_user),
    db: AsyncSession = Depends(get_db),
):
    """Create a new environment."""
    env = await create_environment(db, data.project_id, data.model_dump())
    return env


@router.get("/{env_id}", response_model=EnvironmentResponse)
async def get_env(
    env_id: str,
    current_user: User = Depends(get_current_active_user),
    db: AsyncSession = Depends(get_db),
):
    """Get environment details."""
    env = await get_environment(db, env_id)
    if not env:
        raise HTTPException(status_code=404, detail="Environment not found")
    return env


@router.put("/{env_id}", response_model=EnvironmentResponse)
async def update_env(
    env_id: str,
    data: EnvironmentUpdate,
    current_user: User = Depends(get_current_active_user),
    db: AsyncSession = Depends(get_db),
):
    """Update an environment."""
    env = await update_environment(db, env_id, data.model_dump(exclude_unset=True))
    return env


@router.delete("/{env_id}", status_code=204)
async def delete_env(
    env_id: str,
    current_user: User = Depends(get_current_active_user),
    db: AsyncSession = Depends(get_db),
):
    """Delete an environment."""
    await delete_environment(db, env_id)
    return None
