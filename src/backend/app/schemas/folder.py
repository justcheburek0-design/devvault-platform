"""Folder schemas."""
from pydantic import BaseModel, Field
from typing import Optional
from datetime import datetime


class FolderBase(BaseModel):
    name: str = Field(..., min_length=1, max_length=255)
    parent_id: Optional[str] = None
    sort_order: int = 0


class FolderCreate(FolderBase):
    environment_id: str


class FolderUpdate(BaseModel):
    name: Optional[str] = Field(None, min_length=1, max_length=255)
    parent_id: Optional[str] = None
    sort_order: Optional[int] = None


class FolderResponse(BaseModel):
    id: str
    environment_id: str
    name: str
    parent_id: Optional[str] = None
    sort_order: int
    created_at: datetime
    children_count: int = 0
    secrets_count: int = 0

    class Config:
        from_attributes = True
