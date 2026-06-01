"""Shared service helpers for DevVault."""
from __future__ import annotations

import json
from datetime import datetime
from typing import Any, Iterable, Optional
from fastapi import HTTPException, status
from sqlalchemy import Select, func, or_, select
from sqlalchemy.ext.asyncio import AsyncSession


def as_dict(data: Any) -> dict:
    if data is None:
        return {}
    if isinstance(data, dict):
        return data
    if hasattr(data, "model_dump"):
        return data.model_dump(exclude_unset=True)
    if hasattr(data, "dict"):
        return data.dict(exclude_unset=True)
    return {k: v for k, v in vars(data).items() if not k.startswith("_")}


def now() -> datetime:
    return datetime.utcnow()


def not_found(resource: str = "Resource") -> HTTPException:
    return HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=f"{resource} not found")


def bad_request(detail: str) -> HTTPException:
    return HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=detail)


def forbidden(detail: str = "Not enough permissions") -> HTTPException:
    return HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail=detail)


def unauthorized(detail: str = "Invalid credentials") -> HTTPException:
    return HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail=detail)


def conflict(detail: str) -> HTTPException:
    return HTTPException(status_code=status.HTTP_409_CONFLICT, detail=detail)


def paginate(stmt: Select, page: int = 1, page_size: int = 50) -> Select:
    page = max(page or 1, 1)
    page_size = min(max(page_size or 50, 1), 200)
    return stmt.offset((page - 1) * page_size).limit(page_size)


async def get_or_404(db: AsyncSession, model: Any, obj_id: str, name: Optional[str] = None) -> Any:
    obj = await db.get(model, obj_id)
    if not obj:
        raise not_found(name or model.__name__)
    return obj


def apply_updates(obj: Any, data: Any, allowed: Optional[Iterable[str]] = None) -> Any:
    payload = as_dict(data)
    allowed_set = set(allowed) if allowed else None
    for key, value in payload.items():
        if allowed_set is not None and key not in allowed_set:
            continue
        if value is not None and hasattr(obj, key):
            setattr(obj, key, value)
    if hasattr(obj, "updated_at"):
        obj.updated_at = now()
    return obj


def dumps_details(details: Any) -> str | None:
    if details is None:
        return None
    if isinstance(details, str):
        return details
    return json.dumps(details, default=str)


def parse_csv(value: str | None) -> list[str]:
    if not value:
        return []
    return [x.strip() for x in value.split(",") if x.strip()]


def join_csv(values: Any) -> str | None:
    if values is None:
        return None
    if isinstance(values, str):
        return values
    return ",".join(str(v).strip() for v in values if str(v).strip())

async def scalar_one_or_none(db: AsyncSession, stmt: Select) -> Any:
    return (await db.execute(stmt)).scalar_one_or_none()

async def scalars_all(db: AsyncSession, stmt: Select) -> list[Any]:
    return list((await db.execute(stmt)).scalars().all())
