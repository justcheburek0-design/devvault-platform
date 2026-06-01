"""
DevVault schema package.

Re-exports all Pydantic models used for request/response validation
across the DevVault backend API.
"""

from .user import UserCreate, UserUpdate, UserResponse, UserInDB, UserList
from .auth import Token, TokenData, LoginRequest, RefreshRequest, PasswordReset, PasswordChange
from .project import ProjectCreate, ProjectUpdate, ProjectResponse, ProjectList, ProjectDetail
from .environment import (
    EnvironmentCreate,
    EnvironmentUpdate,
    EnvironmentResponse,
    EnvironmentList,
)
from .secret import (
    SecretCreate,
    SecretUpdate,
    SecretResponse,
    SecretList,
    SecretBulkCreate,
    SecretVersionResponse,
    SecretExport,
)
from .organization import (
    OrganizationCreate,
    OrganizationUpdate,
    OrganizationResponse,
    OrganizationMemberInvite,
    OrganizationMemberResponse,
)
from .webhook import (
    WebhookCreate,
    WebhookUpdate,
    WebhookResponse,
    WebhookDeliveryResponse,
)
from .api_key import APIKeyCreate, APIKeyResponse, APIKeyWithSecret
from .audit import AuditLogResponse, AuditLogList, AuditLogFilter
from .common import PaginatedResponse, HealthCheck, ErrorResponse, StatusCode
from .folder import FolderCreate, FolderUpdate, FolderResponse

__all__ = [
    # User schemas
    "UserCreate",
    "UserUpdate",
    "UserResponse",
    "UserInDB",
    "UserList",
    # Auth schemas
    "Token",
    "TokenData",
    "LoginRequest",
    "RefreshRequest",
    "PasswordReset",
    "PasswordChange",
    # Project schemas
    "ProjectCreate",
    "ProjectUpdate",
    "ProjectResponse",
    "ProjectList",
    "ProjectDetail",
    # Environment schemas
    "EnvironmentCreate",
    "EnvironmentUpdate",
    "EnvironmentResponse",
    "EnvironmentList",
    # Secret schemas
    "SecretCreate",
    "SecretUpdate",
    "SecretResponse",
    "SecretList",
    "SecretBulkCreate",
    "SecretVersionResponse",
    "SecretExport",
    # Organization schemas
    "OrganizationCreate",
    "OrganizationUpdate",
    "OrganizationResponse",
    "OrganizationMemberInvite",
    "OrganizationMemberResponse",
    # Webhook schemas
    "WebhookCreate",
    "WebhookUpdate",
    "WebhookResponse",
    "WebhookDeliveryResponse",
    # API Key schemas
    "APIKeyCreate",
    "APIKeyResponse",
    "APIKeyWithSecret",
    # Audit schemas
    "AuditLogResponse",
    "AuditLogList",
    "AuditLogFilter",
    # Common schemas
    "PaginatedResponse",
    "HealthCheck",
    "ErrorResponse",
    "StatusCode",
    # Folder schemas
    "FolderCreate",
    "FolderUpdate",
    "FolderResponse",
]
