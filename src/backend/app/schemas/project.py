"""Project schemas."""
from pydantic import BaseModel, Field
from typing import Optional
from datetime import datetime


class ProjectBase(BaseModel):
    name: str = Field(..., min_length=1, max_length=255)
    slug: str = Field(..., min_length=1, max_length=100, pattern=r"^[a-z0-9-]+$")
    description: Optional[str] = Field(None, max_length=2000)
    icon: str = "🔐"


class ProjectCreate(ProjectBase):
    organization_id: str
    pass


class ProjectUpdate(BaseModel):
    name: Optional[str] = Field(None, min_length=1, max_length=255)
    description: Optional[str] = Field(None, max_length=2000)
    icon: Optional[str] = None
    is_archived: Optional[bool] = None


class ProjectMemberSchema(BaseModel):
    id: str
    user_id: str
    username: str
    full_name: Optional[str] = None
    role: str
    added_at: datetime

    class Config:
        from_attributes = True


class ProjectResponse(BaseModel):
    """Project representation."""
    id: str
    organization_id: str
    name: str
    slug: str
    description: Optional[str] = None
    icon: str
    is_archived: bool
    created_at: datetime
    updated_at: datetime
    secret_count: int = 0
    environment_count: int = 0
    member_count: int = 0

    class Config:
        from_attributes = True


class ProjectDetail(ProjectResponse):
    """Project with nested data."""
    environments: list[dict] = []
    members: list[ProjectMemberSchema] = []
    webhooks: list[dict] = []


class ProjectListResponse(BaseModel):
    total: int
    page: int
    page_size: int
    items: list[ProjectResponse]
    has_next: bool
    has_prev: bool


class ProjectInviteMember(BaseModel):
    username_or_email: str
    role: str = Field(default="developer", pattern=r"^(owner|admin|developer|viewer)$")


class ProjectMemberRoleUpdate(BaseModel):
    role: str = Field(..., pattern=r"^(owner|admin|developer|viewer)$")
