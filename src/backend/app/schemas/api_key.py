"""API Key schemas."""
from pydantic import BaseModel, Field
from typing import Optional
from datetime import datetime


class APIKeyCreate(BaseModel):
    name: str = Field(..., min_length=1, max_length=255)
    scopes: str = Field(default="read", max_length=500)
    environment_id: Optional[str] = None
    expires_at: Optional[datetime] = None


class APIKeyResponse(BaseModel):
    id: str
    user_id: str
    name: str
    key_prefix: str
    scopes: str
    environment_id: Optional[str] = None
    last_used_at: Optional[datetime] = None
    expires_at: Optional[datetime] = None
    is_active: bool = True
    created_at: datetime

    class Config:
        from_attributes = True


class APIKeyWithSecret(APIKeyResponse):
    """Returned only on creation — contains the full API key."""
    api_key: str


class APIKeyList(BaseModel):
    total: int
    items: list[APIKeyResponse]
