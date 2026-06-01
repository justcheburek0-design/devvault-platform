"""User-related schemas."""
from pydantic import BaseModel, Field, EmailStr, field_validator
from typing import Optional
from datetime import datetime


class UserBase(BaseModel):
    email: EmailStr
    username: str = Field(..., min_length=3, max_length=100, pattern=r"^[a-zA-Z0-9_-]+$")
    full_name: Optional[str] = Field(None, max_length=255)


class UserCreate(UserBase):
    password: str = Field(..., min_length=8, max_length=128)

    @field_validator("password")
    @classmethod
    def validate_password_strength(cls, v):
        if not any(c.isupper() for c in v):
            raise ValueError("Password must contain at least one uppercase letter")
        if not any(c.isdigit() for c in v):
            raise ValueError("Password must contain at least one digit")
        return v


class UserUpdate(BaseModel):
    email: Optional[EmailStr] = None
    full_name: Optional[str] = Field(None, max_length=255)
    avatar_url: Optional[str] = Field(None, max_length=512)


class UserUpdatePassword(BaseModel):
    old_password: str
    new_password: str = Field(..., min_length=8, max_length=128)


class UserInDB(UserBase):
    id: str
    hashed_password: str
    is_active: bool = True
    is_superuser: bool = False
    created_at: datetime
    updated_at: datetime
    last_login: Optional[datetime] = None

    class Config:
        from_attributes = True


class UserResponse(BaseModel):
    """Public user representation."""
    id: str
    email: str
    username: str
    full_name: Optional[str] = None
    avatar_url: Optional[str] = None
    is_active: bool = True
    created_at: datetime
    last_login: Optional[datetime] = None

    class Config:
        from_attributes = True


class UserWithToken(UserResponse):
    """User data with authentication tokens."""
    access_token: str
    refresh_token: str
    token_type: str = "bearer"


class UserListResponse(BaseModel):
    """Paginated user list."""
    total: int
    page: int
    page_size: int
    items: list[UserResponse]
    has_next: bool
    has_prev: bool


class UserMinimal(BaseModel):
    """Minimal user info for nested responses."""
    id: str
    username: str
    full_name: Optional[str] = None

    class Config:
        from_attributes = True
