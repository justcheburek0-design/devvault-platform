"""Secret schemas."""
from pydantic import BaseModel, Field, field_validator
from typing import Optional
from datetime import datetime


class SecretBase(BaseModel):
    key: str = Field(..., min_length=1, max_length=500)
    description: Optional[str] = Field(None, max_length=2000)
    is_masked: bool = True
    tags: Optional[str] = Field(None, max_length=500)
    rotation_days: Optional[int] = Field(None, ge=1, le=3650)
    expires_at: Optional[datetime] = None


class SecretCreate(SecretBase):
    value: str = Field(..., min_length=1, max_length=100000)
    environment_id: str


class SecretUpdate(BaseModel):
    key: Optional[str] = Field(None, min_length=1, max_length=500)
    value: Optional[str] = Field(None, min_length=1, max_length=100000)
    description: Optional[str] = Field(None, max_length=2000)
    is_masked: Optional[bool] = None
    tags: Optional[str] = Field(None, max_length=500)
    rotation_days: Optional[int] = Field(None, ge=1, le=3650)
    expires_at: Optional[datetime] = None
    change_reason: Optional[str] = Field(None, max_length=1000)


class SecretResponse(BaseModel):
    """Secret representation (encrypted, value hidden by default)."""
    id: str
    environment_id: str
    key: str
    value: Optional[str] = None
    value_hint: Optional[str] = None
    description: Optional[str] = None
    is_masked: bool = True
    tags: Optional[str] = None
    rotation_days: Optional[int] = None
    last_rotated_at: Optional[datetime] = None
    expires_at: Optional[datetime] = None
    is_deleted: bool = False
    created_at: datetime
    updated_at: datetime
    created_by: Optional[str] = None
    updated_by: Optional[str] = None
    version_count: int = 0

    class Config:
        from_attributes = True


class SecretReveal(BaseModel):
    """Secret with decrypted value."""
    id: str
    key: str
    value: str
    version: int
    last_updated: datetime


class SecretListResponse(BaseModel):
    total: int
    page: int
    page_size: int
    items: list[SecretResponse]
    has_next: bool
    has_prev: bool


class SecretBulkItem(BaseModel):
    key: str = Field(..., min_length=1, max_length=500)
    value: str = Field(..., min_length=1, max_length=100000)
    description: Optional[str] = None
    is_masked: bool = True
    tags: Optional[str] = None


class SecretBulkCreate(BaseModel):
    environment_id: str
    secrets: list[SecretBulkItem] = Field(..., min_length=1, max_length=1000)


class SecretVersionResponse(BaseModel):
    id: str
    version_number: int
    change_reason: Optional[str] = None
    created_at: datetime
    created_by: Optional[str] = None

    class Config:
        from_attributes = True


class SecretRollbackRequest(BaseModel):
    version_number: int = Field(..., ge=1)


class SecretExport(BaseModel):
    """Export secrets in various formats."""
    format: str = Field(default="env", pattern=r"^(env|json|yaml|toml|dotenv)$")
    environment_id: str
    include_metadata: bool = False


class SecretImport(BaseModel):
    """Import from export."""
    environment_id: str
    format: str = Field(default="env", pattern=r"^(env|json|yaml|toml)$")
    data: str = Field(..., min_length=1)
    overwrite_existing: bool = False


class SecretSearchFilter(BaseModel):
    environment_id: Optional[str] = None
    search: Optional[str] = None
    tags: Optional[str] = None
    page: int = Field(default=1, ge=1)
    page_size: int = Field(default=50, ge=1, le=200)
    show_deleted: bool = False
    only_expiring: bool = False
    only_expired: bool = False
