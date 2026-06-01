"""Organization schemas."""
from pydantic import BaseModel, Field
from typing import Optional, List
from datetime import datetime


class OrganizationBase(BaseModel):
    name: str = Field(..., min_length=1, max_length=255)
    slug: str = Field(..., min_length=1, max_length=100, pattern=r"^[a-z0-9-]+$")
    description: Optional[str] = Field(None, max_length=2000)
    billing_email: Optional[str] = None


class OrganizationCreate(OrganizationBase):
    pass


class OrganizationUpdate(BaseModel):
    name: Optional[str] = Field(None, min_length=1, max_length=255)
    description: Optional[str] = Field(None, max_length=2000)
    billing_email: Optional[str] = None
    plan: Optional[str] = Field(None, pattern=r"^(free|pro|enterprise)$")
    logo_url: Optional[str] = None


class OrganizationResponse(BaseModel):
    id: str
    name: str
    slug: str
    description: Optional[str] = None
    logo_url: Optional[str] = None
    billing_email: Optional[str] = None
    plan: str = "free"
    max_projects: int = 3
    max_members: int = 5
    project_count: int = 0
    member_count: int = 0
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


class OrganizationList(BaseModel):
    total: int
    page: int
    page_size: int
    items: list[OrganizationResponse]
    has_next: bool
    has_prev: bool


class OrganizationMemberInvite(BaseModel):
    email: str
    role: str = Field(default="member", pattern=r"^(owner|admin|member|viewer)$")


class OrganizationMemberResponse(BaseModel):
    id: str
    organization_id: str
    user_id: str
    username: str
    full_name: Optional[str] = None
    email: str
    role: str
    joined_at: datetime

    class Config:
        from_attributes = True


class OrganizationPlanChange(BaseModel):
    plan: str = Field(..., pattern=r"^(free|pro|enterprise)$")
