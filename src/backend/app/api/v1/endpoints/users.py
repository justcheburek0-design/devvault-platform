"""User management endpoints (admin)."""
from fastapi import APIRouter, Depends, Query
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db
from app.models import User
from app.schemas.user import UserResponse, UserListResponse

from app.services import list_users
from app.api import require_admin, PaginationParams, get_pagination

router = APIRouter()


@router.get("/", response_model=UserListResponse)
async def list_all_users(
    search: str = Query(None, description="Search by username/email/name"),
    page: int = Query(1, ge=1),
    page_size: int = Query(50, ge=1, le=200),
    current_user: User = Depends(require_admin),
    db: AsyncSession = Depends(get_db),
):
    """List all users (admin only)."""
    users, total = await list_users(db, search=search, page=page, page_size=page_size)
    return UserListResponse(
        total=total,
        page=page,
        page_size=page_size,
        items=[UserResponse.model_validate(u) for u in users],
        has_next=page * page_size < total,
        has_prev=page > 1,
    )


@router.get("/{user_id}", response_model=UserResponse)
async def get_user(
    user_id: str,
    current_user: User = Depends(require_admin),
    db: AsyncSession = Depends(get_db),
):
    """Get user by ID (admin only)."""
    from app.services import get_user_by_id
    user = await get_user_by_id(db, user_id)
    if not user:
        from fastapi import HTTPException
        raise HTTPException(status_code=404, detail="User not found")
    return user
