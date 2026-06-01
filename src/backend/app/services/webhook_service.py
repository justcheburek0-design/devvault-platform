"""Webhook service."""
import hashlib
import hmac
import json
from datetime import datetime
from typing import Optional
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from fastapi import HTTPException

from app.models import Webhook


async def create_webhook(
    db: AsyncSession, project_id: str, url: str, events: str,
    secret: Optional[str] = None
) -> Webhook:
    webhook = Webhook(
        project_id=project_id,
        url=url,
        events=events,
        secret=secret,
    )
    db.add(webhook)
    await db.flush()
    await db.refresh(webhook)
    return webhook


async def get_webhook(db: AsyncSession, webhook_id: str) -> Optional[Webhook]:
    result = await db.execute(select(Webhook).where(Webhook.id == webhook_id))
    return result.scalar_one_or_none()


async def list_project_webhooks(
    db: AsyncSession, project_id: str
) -> list[Webhook]:
    result = await db.execute(
        select(Webhook).where(Webhook.project_id == project_id)
    )
    return list(result.scalars().all())


async def update_webhook(
    db: AsyncSession, webhook_id: str, data: dict
) -> Webhook:
    webhook = await get_webhook(db, webhook_id)
    if not webhook:
        raise HTTPException(status_code=404, detail="Webhook not found")

    for field in ["url", "events", "secret", "is_active"]:
        if field in data and data[field] is not None:
            setattr(webhook, field, data[field])

    await db.flush()
    await db.refresh(webhook)
    return webhook


async def delete_webhook(db: AsyncSession, webhook_id: str) -> bool:
    webhook = await get_webhook(db, webhook_id)
    if not webhook:
        raise HTTPException(status_code=404, detail="Webhook not found")
    await db.delete(webhook)
    return True


def sign_webhook_payload(payload: dict, secret: str) -> str:
    """Sign webhook payload with HMAC-SHA256."""
    body = json.dumps(payload, sort_keys=True, default=str)
    return hmac.new(
        secret.encode(), body.encode(), hashlib.sha256
    ).hexdigest()


async def deliver_webhook(
    webhook: Webhook, event_type: str, payload: dict
) -> dict:
    """Deliver webhook event (synchronous wrapper)."""
    import httpx

    full_payload = {
        "event": event_type,
        "timestamp": datetime.utcnow().isoformat(),
        "data": payload,
    }

    headers = {"Content-Type": "application/json"}
    if webhook.secret:
        signature = sign_webhook_payload(full_payload, webhook.secret)
        headers["X-DevVault-Signature"] = f"sha256={signature}"

    try:
        async with httpx.AsyncClient(timeout=10) as client:
            response = await client.post(
                webhook.url, json=full_payload, headers=headers
            )
            return {
                "success": response.status_code < 400,
                "status_code": response.status_code,
                "response_body": response.text[:500],
            }
    except Exception as e:
        return {
            "success": False,
            "status_code": None,
            "response_body": str(e)[:500],
        }
