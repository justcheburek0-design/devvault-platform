"""
Common/shared Pydantic schemas used across multiple DevVault API endpoints.

Includes generic pagination wrappers, health-check payloads, and standardised
error responses so that every router returns a consistent JSON shape.
"""

from __future__ import annotations

from datetime import datetime
from enum import Enum
from typing import Any, Generic, Optional, TypeVar

from pydantic import BaseModel, Field, ConfigDict

# ---------------------------------------------------------------------------
# Shared type variable for generic pagination
# ---------------------------------------------------------------------------
T = TypeVar("T")


# ---------------------------------------------------------------------------
# StatusCode enum
# ---------------------------------------------------------------------------
class StatusCode(str, Enum):
    """Standardised status codes returned in API response envelopes."""

    SUCCESS = "success"
    ERROR = "error"
    PENDING = "pending"
    PARTIAL = "partial"
    UNAUTHORIZED = "unauthorized"
    FORBIDDEN = "forbidden"
    NOT_FOUND = "not_found"
    CONFLICT = "conflict"
    UNPROCESSABLE = "unprocessable_entity"
    RATE_LIMITED = "rate_limited"
    INTERNAL_ERROR = "internal_server_error"
    SERVICE_UNAVAILABLE = "service_unavailable"


# ---------------------------------------------------------------------------
# Health-check
# ---------------------------------------------------------------------------
class HealthCheck(BaseModel):
    """
    Response model for the ``GET /health`` endpoint.

    Returns the overall service status along with the current server time
    so that callers can diagnose clock-drift or partial outages.
    """

    model_config = ConfigDict(from_attributes=True)

    status: str = Field(
        default="ok",
        description="Overall service health — ``ok`` or ``degraded``.",
    )
    version: str = Field(
        default="0.1.0",
        description="Semantic version of the running application.",
    )
    timestamp: datetime = Field(
        default_factory=datetime.utcnow,
        description="UTC timestamp when the health check was generated.",
    )
    database: Optional[str] = Field(
        default=None,
        description="Database connectivity status — ``connected`` / ``disconnected`` / ``None``.",
    )
    redis: Optional[str] = Field(
        default=None,
        description="Redis connectivity status — ``connected`` / ``disconnected`` / ``None``.",
    )
    uptime_seconds: Optional[float] = Field(
        default=None,
        description="Process uptime in seconds.",
    )


# ---------------------------------------------------------------------------
# Error response
# ---------------------------------------------------------------------------
class ErrorDetail(BaseModel):
    """A single validation-error detail following RFC 7807."""

    model_config = ConfigDict(from_attributes=True)

    field: Optional[str] = Field(
        default=None,
        description="Dot-separated path to the field that failed validation.",
    )
    message: str = Field(
        ...,
        description="Human-readable error message.",
    )
    code: Optional[str] = Field(
        default=None,
        description="Machine-readable error code, e.g. ``required``, ``min_length``.",
    )


class ErrorResponse(BaseModel):
    """
    Standard error-response payload.

    Follows the `RFC 7807`_ ``application/problem+json`` shape while
    remaining flat enough for simple client consumption.

    .. _RFC 7807: https://www.rfc-editor.org/rfc/rfc7807
    """

    model_config = ConfigDict(from_attributes=True)

    status_code: int = Field(
        ...,
        description="HTTP status code.",
    )
    message: str = Field(
        ...,
        description="Short, human-readable summary of the problem.",
    )
    detail: Optional[str] = Field(
        default=None,
        description="Longer explanation, potentially including remediation steps.",
    )
    errors: list[ErrorDetail] = Field(
        default_factory=list,
        description="Per-field validation errors, if applicable.",
    )
    request_id: Optional[str] = Field(
        default=None,
        description="Correlation ID for log look-up.",
    )
    timestamp: datetime = Field(
        default_factory=datetime.utcnow,
        description="UTC timestamp when the error occurred.",
    )


# ---------------------------------------------------------------------------
# Pagination
# ---------------------------------------------------------------------------
class PaginationMeta(BaseModel):
    """Metadata block embedded in every paginated response."""

    model_config = ConfigDict(from_attributes=True)

    page: int = Field(
        default=1,
        ge=1,
        description="Current page number (1-indexed).",
    )
    per_page: int = Field(
        default=25,
        ge=1,
        le=200,
        description="Number of items per page.",
    )
    total_items: int = Field(
        default=0,
        ge=0,
        description="Total number of items across all pages.",
    )
    total_pages: int = Field(
        default=0,
        ge=0,
        description="Total number of pages.",
    )
    has_next: bool = Field(
        default=False,
        description="Whether another page exists after the current one.",
    )
    has_previous: bool = Field(
        default=False,
        description="Whether a page exists before the current one.",
    )


class PaginatedResponse(BaseModel, Generic[T]):
    """
    Wraps any list-based response with pagination metadata.

    Usage in FastAPI::

        @app.get("/items", response_model=PaginatedResponse[ItemResponse])
        def list_items(page: int = 1, per_page: int = 25):
            ...
    """

    model_config = ConfigDict(from_attributes=True)

    data: list[T] = Field(
        default_factory=list,
        description="List of items for the current page.",
    )
    meta: PaginationMeta = Field(
        default_factory=PaginationMeta,
        description="Pagination metadata.",
    )


# ---------------------------------------------------------------------------
# Simple message / ack response
# ---------------------------------------------------------------------------
class MessageResponse(BaseModel):
    """Lightweight acknowledgement response used by delete/disable endpoints."""

    model_config = ConfigDict(from_attributes=True)

    status: StatusCode = Field(
        default=StatusCode.SUCCESS,
        description="Operation status.",
    )
    message: str = Field(
        default="Operation completed successfully.",
        description="Human-readable confirmation message.",
    )
