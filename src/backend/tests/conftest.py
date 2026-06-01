"""Test configuration and fixtures for DevVault."""

import pytest
import asyncio
from httpx import AsyncClient, ASGITransport
from asgi_lifespan import LifespanManager
from unittest.mock import AsyncMock, MagicMock, patch
from uuid import uuid4

from app.main import app
from app.core.database import get_db
from app.core.settings import Settings
from app.core.encryption import EncryptionService
from app.core.security import get_password_hash


# ── Fixtures ──────────────────────────────────────────────────────────────────

@pytest.fixture(scope="session")
def event_loop():
    """Create an event loop for the test session."""
    loop = asyncio.new_event_loop()
    yield loop
    loop.close()


@pytest.fixture
def test_settings():
    """Create test settings."""
    return Settings(
        SECRET_KEY="test-secret-key-for-testing-only-32bytes!",
        ENCRYPTION_KEY="test-encryption-key-32-bytes-long!!",
        DATABASE_URL="sqlite+aiosqlite:///./test_devvault.db",
        REDIS_URL="redis://localhost:6379/1",
        LOG_LEVEL="debug",
    )


@pytest.fixture
def test_encryption():
    """Create a test encryption service."""
    return EncryptionService(b"test-encryption-key-32-bytes-lng!")


@pytest.fixture
def mock_user():
    """Return mock user data."""
    return {
        "id": str(uuid4()),
        "email": "test@example.com",
        "full_name": "Test User",
        "hashed_password": get_password_hash("test-password-123"),
        "is_active": True,
        "is_superuser": False,
    }


@pytest.fixture
def mock_organization():
    """Return mock organization data."""
    return {
        "id": str(uuid4()),
        "name": "Test Organization",
        "slug": "test-org",
        "owner_id": str(uuid4()),
        "is_active": True,
    }


@pytest.fixture
def mock_project(mock_organization):
    """Return mock project data."""
    return {
        "id": str(uuid4()),
        "organization_id": mock_organization["id"],
        "name": "Test Project",
        "slug": "test-project",
        "owner_id": mock_organization["owner_id"],
        "is_archived": False,
    }


@pytest.fixture
def mock_environment(mock_project):
    """Return mock environment data."""
    return {
        "id": str(uuid4()),
        "project_id": mock_project["id"],
        "name": "Production",
        "slug": "production",
        "is_protected": True,
    }


@pytest.fixture
def mock_secret(mock_environment):
    """Return mock secret data."""
    return {
        "id": str(uuid4()),
        "environment_id": mock_environment["id"],
        "key_hash": "hash:DATABASE_URL",
        "encrypted_value": "enc:postgres://user:pass@localhost/db",
        "version_number": 1,
        "tags": ["production", "database"],
        "created_by": str(uuid4()),
    }


@pytest.fixture
def auth_headers():
    """Return mock auth headers."""
    import jwt
    from datetime import datetime, timezone, timedelta

    user_id = str(uuid4())
    secret = "test-secret-key-for-testing-only-32bytes!"
    token = jwt.encode(
        {
            "sub": user_id,
            "exp": datetime.now(timezone.utc) + timedelta(hours=1),
            "type": "access",
        },
        secret,
        algorithm="HS256",
    )
    return {
        "Authorization": f"Bearer {token}",
        "Content-Type": "application/json",
    }


@pytest.fixture
def api_key_headers():
    """Return mock API key headers."""
    return {
        "X-API-Key": "dv_test_api_key_1234567890abcdef",
        "Content-Type": "application/json",
    }


@pytest.fixture
def client():
    """Create a synchronous test client."""
    from starlette.testclient import TestClient
    return TestClient(app)


@pytest.fixture
@pytest.mark.anyio
async def async_client():
    """Create an async test client."""
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as ac:
        yield ac


@pytest.fixture
def auth_client(client, auth_headers):
    """Create an authenticated test client."""
    class AuthenticatedClient:
        def __init__(self, client, headers):
            self._client = client
            self._headers = headers

        def get(self, url, **kwargs):
            return self._client.get(url, headers=self._headers, **kwargs)

        def post(self, url, **kwargs):
            return self._client.post(url, headers=self._headers, **kwargs)

        def put(self, url, **kwargs):
            return self._client.put(url, headers=self._headers, **kwargs)

        def patch(self, url, **kwargs):
            return self._client.patch(url, headers=self._headers, **kwargs)

        def delete(self, url, **kwargs):
            return self._client.delete(url, headers=self._headers, **kwargs)

    return AuthenticatedClient(client, auth_headers)
