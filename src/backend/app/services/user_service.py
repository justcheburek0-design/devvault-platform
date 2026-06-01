"""User management service."""
from typing import Optional
from sqlalchemy import select, func
from sqlalchemy.ext.asyncio import AsyncSession
from fastapi import HTTPException, status

from app.models import User
from app.core.security import hash_password


async def list_users(
    db: AsyncSession,
    search: Optional[str] = None,
    page: int = 1,
    page_size: int = 50,
    is_active: Optional[bool] = None,
) -> tuple[list[User], int]:
    """List users with filtering and pagination."""
    query = select(User)
    count_query = select(func.count(User.id))

    if search:
        search_filter = f"%{search}%"
        query = query.where(
            User.username.ilike(search_filter)
            | User.email.ilike(search_filter)
            | User.full_name.ilike(search_filter)
        )
        count_query = count_query.where(
            User.username.ilike(search_filter)
            | User.email.ilike(search_filter)
            | User.full_name.ilike(search_filter)
        )

    if is_active is not None:
        query = query.where(User.is_active == is_active)
        count_query = count_query.where(User.is_active == is_active)

    # Get total count
    total_result = await db.execute(count_query)
    total = total_result.scalar()

    # Get paginated results
    query = query.order_by(User.created_at.desc())
    query = query.offset((page - 1) * page_size).limit(page_size)
    result = await db.execute(query)
    users = list(result.scalars().all())

    return users, total


async def update_user(
    db: AsyncSession, user_id: str, data: dict, is_admin: bool = False
) -> User:
    """Update user profile."""
    result = await db.execute(select(User).where(User.id == user_id))
    user = result.scalar_one_or_none()
    if not user:
        raise HTTPException(status_code=404, detail="User not found")

    allowed_fields = ["full_name", "avatar_url"]
    if is_admin:
        allowed_fields.extend(["email", "is_active", "is_superuser"])

    for field in allowed_fields:
        if field in data and data[field] is not None:
            setattr(user, field, data[field])

    await db.flush()
    await db.refresh(user)
    return user


async def delete_user(db: AsyncSession, user_id: str) -> bool:
    """Soft-deactivate user account."""
    result = await db.execute(select(User).where(User.id == user_id))
    user = result.scalar_one_or_none()
    if not user:
        raise HTTPException(status_code=404, detail="User not found")

    user.is_active = False
    await db.flush()
    return True
