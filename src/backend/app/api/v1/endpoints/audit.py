"""Audit log endpoints."""
from datetime import datetime
from fastapi import APIRouter, Depends, Query
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db
from app.models import User
from app.schemas.audit import AuditLogList, AuditLogFilter

from app.services import list_audit_logs
from app.api import get_current_active_user

router = APIRouter()


@router.get("/", response_model=AuditLogList)
async def list_audit(
    project_id: str = Query(None),
    organization_id: str = Query(None),
    user_id: str = Query(None),
    action: str = Query(None),
    resource_type: str = Query(None),
    start_date: datetime = Query(None),
    end_date: datetime = Query(None),
    page: int = Query(1, ge=1),
    page_size: int = Query(50, ge=1, le=200),
    current_user: User = Depends(get_current_active_user),
    db: AsyncSession = Depends(get_db),
):
    """Query audit logs with filtering."""
    items, total = await list_audit_logs(
        db,
        user_id=user_id,
        organization_id=organization_id,
        project_id=project_id,
        action=action,
        resource_type=resource_type,
        start_date=start_date,
        end_date=end_date,
        page=page,
        page_size=page_size,
    )
    return AuditLogList(
        total=total,
        page=page,
        page_size=page_size,
        items=items,
        has_next=page * page_size < total,
        has_prev=page > 1,
    )


@router.get("/actions")
async def list_available_actions(
    current_user: User = Depends(get_current_active_user),
):
    """List available audit log actions/filters."""
    return {
        "actions": [
            "auth.login", "auth.logout", "auth.register",
            "secret.create", "secret.read", "secret.update", "secret.delete", "secret.reveal",
            "secret.export", "secret.bulk_import", "secret.rollback",
            "project.create", "project.update", "project.delete", "project.archive",
            "environment.create", "environment.update", "environment.delete",
            "organization.create", "organization.update",
            "webhook.create", "webhook.update", "webhook.trigger",
            "api_key.create", "api_key.revoke",
        ],
        "resource_types": [
            "secret", "project", "environment", "organization",
            "user", "webhook", "api_key", "folder",
        ],
    }
