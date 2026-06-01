"""Webhook schemas."""
from pydantic import BaseModel, Field
from typing import Optional, List
from datetime import datetime


class WebhookBase(BaseModel):
    url: str = Field(..., max_length=500)
    events: str = Field(..., max_length=500)
    is_active: bool = True


class WebhookCreate(WebhookBase):
    project_id: str
    secret: Optional[str] = Field(None, max_length=256)


class WebhookUpdate(BaseModel):
    url: Optional[str] = Field(None, max_length=500)
    events: Optional[str] = Field(None, max_length=500)
    secret: Optional[str] = Field(None, max_length=256)
    is_active: Optional[bool] = None


class WebhookResponse(BaseModel):
    id: str
    project_id: str
    url: str
    events: str
    is_active: bool = True
    failure_count: int = 0
    last_triggered_at: Optional[datetime] = None
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


class WebhookDeliveryResponse(BaseModel):
    id: str
    webhook_id: str
    event_type: str
    status_code: Optional[int] = None
    success: bool
    response_body: Optional[str] = None
    duration_ms: float = 0.0
    created_at: datetime

    class Config:
        from_attributes = True


class WebhookTest(BaseModel):
    event_type: str = "secret.created"
