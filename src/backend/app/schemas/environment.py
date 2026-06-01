"""Environment schemas."""
from pydantic import BaseModel, Field
from typing import Optional
from datetime import datetime
import re


class EnvironmentBase(BaseModel):
    name: str = Field(..., min_length=1, max_length=100)
    slug: str = Field(..., min_length=1, max_length=50, pattern=r"^[a-z0-9-]+$")
    description: Optional[str] = Field(None, max_length=500)
    color: str = Field(default="#6366f1", pattern=r"^#[0-9a-fA-F]{6}$")
    sort_order: int = Field(default=0, ge=0)


class EnvironmentCreate(EnvironmentBase):
    project_id: str


class EnvironmentUpdate(BaseModel):
    name: Optional[str] = Field(None, min_length=1, max_length=100)
    slug: Optional[str] = Field(None, min_length=1, max_length=50, pattern=r"^[a-z0-9-]+$")
    description: Optional[str] = Field(None, max_length=500)
    color: Optional[str] = Field(None, pattern=r"^#[0-9a-fA-F]{6}$")
    sort_order: Optional[int] = Field(None, ge=0)


class EnvironmentResponse(BaseModel):
    id: str
    project_id: str
    name: str
    slug: str
    description: Optional[str] = None
    color: str
    sort_order: int
    created_at: datetime
    secret_count: int = 0

    class Config:
        from_attributes = True


class EnvironmentListResponse(BaseModel):
    total: int
    page: int
    page_size: int
    items: list[EnvironmentResponse]
    has_next: bool
    has_prev: bool
