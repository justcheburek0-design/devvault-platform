"""Project management service."""
from datetime import datetime
from typing import Optional
from sqlalchemy import select, func
from sqlalchemy.ext.asyncio import AsyncSession
from fastapi import HTTPException, status

from app.models import Project, ProjectMember, Environment


async def create_project(
    db: AsyncSession,
    data: dict,
    creator_id: str,
) -> Project:
    """Create a new project with default environments."""
    # Check slug uniqueness within org
    existing = await db.execute(
        select(Project).where(
            Project.organization_id == data["organization_id"],
            Project.slug == data["slug"],
        )
    )
    if existing.scalar_one_or_none():
        raise HTTPException(status_code=409, detail="Project slug already exists in this organization")

    project = Project(
        organization_id=data["organization_id"],
        name=data["name"],
        slug=data["slug"],
        description=data.get("description"),
        icon=data.get("icon", "🔐"),
    )
    db.add(project)
    await db.flush()

    # Add creator as owner
    member = ProjectMember(
        project_id=project.id,
        user_id=creator_id,
        role="owner",
        added_by=creator_id,
    )
    db.add(member)

    # Create default environments
    default_envs = [
        {"name": "Development", "slug": "dev", "color": "#22c55e", "sort_order": 1},
        {"name": "Staging", "slug": "staging", "color": "#f59e0b", "sort_order": 2},
        {"name": "Production", "slug": "prod", "color": "#ef4444", "sort_order": 3},
    ]
    for env_data in default_envs:
        env = Environment(
            project_id=project.id,
            name=env_data["name"],
            slug=env_data["slug"],
            color=env_data["color"],
            sort_order=env_data["sort_order"],
        )
        db.add(env)

    await db.flush()
    await db.refresh(project)
    return project


async def get_project(db: AsyncSession, project_id: str) -> Optional[Project]:
    result = await db.execute(select(Project).where(Project.id == project_id))
    return result.scalar_one_or_none()


async def list_organization_projects(
    db: AsyncSession,
    organization_id: str,
    search: Optional[str] = None,
    page: int = 1,
    page_size: int = 50,
) -> tuple[list[Project], int]:
    query = select(Project).where(
        Project.organization_id == organization_id,
    )
    count_query = select(func.count(Project.id)).where(
        Project.organization_id == organization_id,
    )

    if search:
        f = f"%{search}%"
        query = query.where(Project.name.ilike(f) | Project.slug.ilike(f))
        count_query = count_query.where(Project.name.ilike(f) | Project.slug.ilike(f))

    total_result = await db.execute(count_query)
    total = total_result.scalar()

    query = query.order_by(Project.created_at.desc())
    query = query.offset((page - 1) * page_size).limit(page_size)
    result = await db.execute(query)
    return list(result.scalars().all()), total


async def update_project(db: AsyncSession, project_id: str, data: dict) -> Project:
    project = await get_project(db, project_id)
    if not project:
        raise HTTPException(status_code=404, detail="Project not found")

    for field in ["name", "description", "icon", "is_archived"]:
        if field in data and data[field] is not None:
            setattr(project, field, data[field])

    await db.flush()
    await db.refresh(project)
    return project


async def delete_project(db: AsyncSession, project_id: str) -> bool:
    project = await get_project(db, project_id)
    if not project:
        raise HTTPException(status_code=404, detail="Project not found")
    await db.delete(project)
    return True


async def get_project_stats(db: AsyncSession, project_id: str) -> dict:
    """Get project statistics."""
    env_count = await db.execute(
        select(func.count(Environment.id)).where(Environment.project_id == project_id)
    )
    secret_count = await db.execute(
        select(func.count(Environment.id)).where(Environment.project_id == project_id)
    )
    return {
        "environment_count": env_count.scalar(),
        "member_count": 0,
    }
