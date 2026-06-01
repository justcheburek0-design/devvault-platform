"""Environment management service."""
from typing import Optional
from sqlalchemy import select, func
from sqlalchemy.ext.asyncio import AsyncSession
from fastapi import HTTPException

from app.models import Environment, Secret


async def create_environment(
    db: AsyncSession, project_id: str, data: dict
) -> Environment:
    """Create a new environment in a project."""
    existing = await db.execute(
        select(Environment).where(
            Environment.project_id == project_id,
            Environment.slug == data["slug"],
        )
    )
    if existing.scalar_one_or_none():
        raise HTTPException(status_code=409, detail="Environment slug already exists")

    env = Environment(
        project_id=project_id,
        name=data["name"],
        slug=data["slug"],
        description=data.get("description"),
        color=data.get("color", "#6366f1"),
        sort_order=data.get("sort_order", 0),
    )
    db.add(env)
    await db.flush()
    await db.refresh(env)
    return env


async def get_environment(db: AsyncSession, env_id: str) -> Optional[Environment]:
    result = await db.execute(select(Environment).where(Environment.id == env_id))
    return result.scalar_one_or_none()


async def list_project_environments(
    db: AsyncSession, project_id: str
) -> list[Environment]:
    result = await db.execute(
        select(Environment).where(Environment.project_id == project_id).order_by(Environment.sort_order)
    )
    return list(result.scalars().all())


async def update_environment(
    db: AsyncSession, env_id: str, data: dict
) -> Environment:
    env = await get_environment(db, env_id)
    if not env:
        raise HTTPException(status_code=404, detail="Environment not found")

    for field in ["name", "slug", "description", "color", "sort_order"]:
        if field in data and data[field] is not None:
            setattr(env, field, data[field])

    await db.flush()
    await db.refresh(env)
    return env


async def delete_environment(db: AsyncSession, env_id: str) -> bool:
    env = await get_environment(db, env_id)
    if not env:
        raise HTTPException(status_code=404, detail="Environment not found")
    await db.delete(env)
    return True


async def count_secrets_in_environment(db: AsyncSession, env_id: str) -> int:
    result = await db.execute(
        select(func.count(Secret.id)).where(
            Secret.environment_id == env_id,
            Secret.is_deleted == False,
        )
    )
    return result.scalar()
