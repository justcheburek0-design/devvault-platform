"""Authentication endpoints."""
from datetime import datetime
from fastapi import APIRouter, Depends, HTTPException, Request, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db
from app.core.security import decode_token
from app.models import User
from app.schemas.auth import (
    Token, LoginRequest, RefreshRequest, PasswordChange
)
from app.schemas.user import UserCreate, UserResponse, UserWithToken, UserUpdate
from app.services import (
    register_user, authenticate, create_tokens,
    get_user_by_id, change_password
)
from app.api import get_current_active_user

router = APIRouter()


@router.post("/register", response_model=UserWithToken, status_code=201)
async def register(user_data: UserCreate, db: AsyncSession = Depends(get_db)):
    """Register a new user account."""
    user = await register_user(db, user_data)
    tokens = create_tokens(user.id)
    return {
        "id": user.id,
        "email": user.email,
        "username": user.username,
        "full_name": user.full_name,
        "avatar_url": user.avatar_url,
        "is_active": user.is_active,
        "created_at": user.created_at,
        "last_login": user.last_login,
        "access_token": tokens["access_token"],
        "refresh_token": tokens["refresh_token"],
        "token_type": "bearer",
    }


@router.post("/login", response_model=UserWithToken)
async def login(request: LoginRequest, db: AsyncSession = Depends(get_db)):
    """Authenticate and get tokens."""
    user = await authenticate(db, request.email_or_username, request.password)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid credentials",
        )

    tokens = create_tokens(user.id)
    return {
        "id": user.id,
        "email": user.email,
        "username": user.username,
        "full_name": user.full_name,
        "avatar_url": user.avatar_url,
        "is_active": user.is_active,
        "created_at": user.created_at,
        "last_login": user.last_login,
        "access_token": tokens["access_token"],
        "refresh_token": tokens["refresh_token"],
        "token_type": "bearer",
    }


@router.post("/refresh", response_model=Token)
async def refresh(request: RefreshRequest, db: AsyncSession = Depends(get_db)):
    """Refresh access token."""
    from app.services.auth_service import refresh_access_token
    return await refresh_access_token(db, request.refresh_token)


@router.post("/logout")
async def logout():
    """Client-side logout (remove tokens)."""
    return {"message": "Successfully logged out"}


@router.post("/password/change")
async def update_password(
    data: PasswordChange,
    current_user: User = Depends(get_current_active_user),
    db: AsyncSession = Depends(get_db),
):
    """Change current user password."""
    success = await change_password(db, current_user.id, data.old_password, data.new_password)
    return {"message": "Password changed successfully", "success": success}


@router.get("/me", response_model=UserResponse)
async def get_me(current_user: User = Depends(get_current_active_user)):
    """Get current user profile."""
    return current_user


@router.put("/me", response_model=UserResponse)
async def update_me(
    data: UserUpdate,
    current_user: User = Depends(get_current_active_user),
    db: AsyncSession = Depends(get_db),
):
    """Update current user profile."""
    from app.services.user_service import update_user
    user = await update_user(db, current_user.id, data.model_dump(exclude_unset=True))
    return user
