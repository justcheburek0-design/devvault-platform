"""Webhook endpoints."""
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db
from app.models import User
from app.schemas.webhook import (
    WebhookCreate, WebhookUpdate, WebhookResponse
)
from app.services import (
    create_webhook, get_webhook, list_project_webhooks,
    update_webhook, delete_webhook
)
from app.api import get_current_active_user

router = APIRouter()


@router.get("/project/{project_id}")
async def list_webhooks(
    project_id: str,
    current_user: User = Depends(get_current_active_user),
    db: AsyncSession = Depends(get_db),
):
    """List webhooks for a project."""
    webhooks = await list_project_webhooks(db, project_id)
    return {"total": len(webhooks), "items": [WebhookResponse.model_validate(w) for w in webhooks]}


@router.post("/", response_model=WebhookResponse, status_code=201)
async def create_new_webhook(
    data: WebhookCreate,
    current_user: User = Depends(get_current_active_user),
    db: AsyncSession = Depends(get_db),
):
    """Create a new webhook."""
    webhook = await create_webhook(
        db, data.project_id, data.url, data.events, data.secret
    )
    return webhook


@router.get("/{webhook_id}", response_model=WebhookResponse)
async def get_webhook_detail(
    webhook_id: str,
    current_user: User = Depends(get_current_active_user),
    db: AsyncSession = Depends(get_db),
):
    """Get webhook details."""
    webhook = await get_webhook(db, webhook_id)
    if not webhook:
        raise HTTPException(status_code=404, detail="Webhook not found")
    return webhook


@router.put("/{webhook_id}", response_model=WebhookResponse)
async def update_webhook_endpoint(
    webhook_id: str,
    data: WebhookUpdate,
    current_user: User = Depends(get_current_active_user),
    db: AsyncSession = Depends(get_db),
):
    """Update a webhook."""
    webhook = await update_webhook(db, webhook_id, data.model_dump(exclude_unset=True))
    return webhook


@router.delete("/{webhook_id}", status_code=204)
async def delete_webhook_endpoint(
    webhook_id: str,
    current_user: User = Depends(get_current_active_user),
    db: AsyncSession = Depends(get_db),
):
    """Delete a webhook."""
    await delete_webhook(db, webhook_id)
    return None


@router.get("/{webhook_id}/deliveries")
async def get_webhook_deliveries(
    webhook_id: str,
    current_user: User = Depends(get_current_active_user),
    db: AsyncSession = Depends(get_db),
):
    """Get webhook delivery history."""
    return {"total": 0, "items": [], "message": "Delivery history available in logs"}
