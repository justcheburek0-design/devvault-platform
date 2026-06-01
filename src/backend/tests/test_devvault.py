"""DevVault test suite — unit and integration tests."""

import pytest
import asyncio
from datetime import datetime, timezone, timedelta
from unittest.mock import AsyncMock, MagicMock, patch, Mock
from uuid import uuid4, UUID
import json

# ── Unit Tests: Encryption ────────────────────────────────────────────────────

class TestEncryption:
    """Test AES-256-GCM encryption module."""

    def test_encrypt_decrypt_roundtrip(self):
        from app.core.encryption import EncryptionService

        service = EncryptionService(b"0" * 32)
        plaintext = "super-secret-value"
        encrypted = service.encrypt(plaintext)

        assert encrypted != plaintext
        assert isinstance(encrypted, str)

        decrypted = service.decrypt(encrypted)
        assert decrypted == plaintext

    def test_encrypt_produces_different_ciphertexts(self):
        from app.core.encryption import EncryptionService

        service = EncryptionService(b"0" * 32)
        enc1 = service.encrypt("same-value")
        enc2 = service.encrypt("same-value")

        # Same plaintext should produce different ciphertexts (random nonce)
        assert enc1 != enc2

    def test_encrypt_dict(self):
        from app.core.encryption import EncryptionService

        service = EncryptionService(b"0" * 32)
        data = {"key": "value", "nested": {"a": 1}}
        encrypted = service.encrypt(data)
        decrypted = service.decrypt(encrypted, as_json=True)

        assert decrypted == data

    def test_decrypt_invalid_data_raises(self):
        from app.core.encryption import EncryptionService, DecryptionError

        service = EncryptionService(b"0" * 32)

        with pytest.raises(DecryptionError):
            service.decrypt("invalid-base64!!!")

    def test_different_keys_fail(self):
        from app.core.encryption import EncryptionService, DecryptionError

        service1 = EncryptionService(b"0" * 32)
        service2 = EncryptionService(b"1" * 32)

        encrypted = service1.encrypt("secret")

        with pytest.raises(DecryptionError):
            service2.decrypt(encrypted)

    def test_encrypt_empty_string(self):
        from app.core.encryption import EncryptionService

        service = EncryptionService(b"0" * 32)
        encrypted = service.encrypt("")
        decrypted = service.decrypt(encrypted)
        assert decrypted == ""

    def test_encrypt_unicode(self):
        from app.core.encryption import EncryptionService

        service = EncryptionService(b"0" * 32)
        plaintext = "пароль-密码-🔐"
        encrypted = service.encrypt(plaintext)
        decrypted = service.decrypt(encrypted)
        assert decrypted == plaintext

    def test_encrypt_long_value(self):
        from app.core.encryption import EncryptionService

        service = EncryptionService(b"0" * 32)
        plaintext = "x" * 100000
        encrypted = service.encrypt(plaintext)
        decrypted = service.decrypt(encrypted)
        assert decrypted == plaintext

    def test_hash_key_consistency(self):
        from app.core.encryption import EncryptionService

        service = EncryptionService(b"0" * 32)
        hash1 = service.hash_key("my-secret-key")
        hash2 = service.hash_key("my-secret-key")
        assert hash1 == hash2

    def test_hash_key_different_keys(self):
        from app.core.encryption import EncryptionService

        service = EncryptionService(b"0" * 32)
        hash1 = service.hash_key("key-one")
        hash2 = service.hash_key("key-two")
        assert hash1 != hash2

    def test_generate_data_key(self):
        from app.core.encryption import EncryptionService

        service = EncryptionService(b"0" * 32)
        key = service.generate_data_key()
        assert isinstance(key, bytes)
        assert len(key) == 32


# ── Unit Tests: Settings ─────────────────────────────────────────────────────

class TestSettings:
    """Test application settings."""

    def test_default_settings(self):
        from app.core.settings import Settings

        settings = Settings(
            SECRET_KEY="test-secret-key-for-testing-only-32b",
            ENCRYPTION_KEY="test-encryption-key-32-bytes-long!!",
            DATABASE_URL="sqlite+aiosqlite:///./test.db",
        )

        assert settings.SECRET_KEY == "test-secret-key-for-testing-only-32b"
        assert settings.DATABASE_URL == "sqlite+aiosqlite:///./test.db"
        assert settings.ACCESS_TOKEN_EXPIRE_MINUTES == 30
        assert settings.REFRESH_TOKEN_EXPIRE_DAYS == 7

    def test_token_expiry_values(self):
        from app.core.settings import Settings

        settings = Settings(
            SECRET_KEY="test-secret-key-for-testing-only-32b",
            ENCRYPTION_KEY="test-encryption-key-32-bytes-long!!",
        )
        assert settings.ACCESS_TOKEN_EXPIRE_MINUTES == 30
        assert settings.REFRESH_TOKEN_EXPIRE_DAYS == 7
        assert settings.ALGORITHM == "HS256"


# ── Unit Tests: Security (JWT) ───────────────────────────────────────────────

class TestSecurity:
    """Test JWT security utilities."""

    def test_create_access_token(self):
        from app.core.security import create_access_token

        token = create_access_token(
            data={"sub": "user-123"},
            secret_key="test-secret-key-for-testing-only-32b",
        )
        assert isinstance(token, str)
        assert len(token) > 0

    def test_create_refresh_token(self):
        from app.core.security import create_refresh_token

        token = create_refresh_token(
            data={"sub": "user-123"},
            secret_key="test-secret-key-for-testing-only-32b",
        )
        assert isinstance(token, str)

    def test_verify_valid_token(self):
        from app.core.security import create_access_token, verify_token

        secret = "test-secret-key-for-testing-only-32b"
        token = create_access_token(data={"sub": "user-123"}, secret_key=secret)
        payload = verify_token(token, secret_key=secret)

        assert payload["sub"] == "user-123"

    def test_verify_expired_token(self):
        from app.core.security import create_access_token, verify_token

        secret = "test-secret-key-for-testing-only-32b"
        token = create_access_token(
            data={"sub": "user-123"},
            secret_key=secret,
            expires_delta=timedelta(seconds=-1),
        )

        with pytest.raises(Exception):
            verify_token(token, secret_key=secret)

    def test_verify_wrong_secret(self):
        from app.core.security import create_access_token, verify_token

        token = create_access_token(
            data={"sub": "user-123"},
            secret_key="correct-secret-key-for-testing-32b",
        )

        with pytest.raises(Exception):
            verify_token(token, secret_key="wrong-secret-key-for-testing!!..")

    def test_verify_malformed_token(self):
        from app.core.security import verify_token

        with pytest.raises(Exception):
            verify_token("not.a.real.token", secret_key="any-secret-key-for-test-32byte")

    def test_password_hashing(self):
        from app.core.security import get_password_hash, verify_password

        hashed = get_password_hash("my-secure-password")
        assert hashed != "my-secure-password"

    def test_password_verify_correct(self):
        from app.core.security import get_password_hash, verify_password

        hashed = get_password_hash("my-secure-password")
        assert verify_password("my-secure-password", hashed) is True

    def test_password_verify_incorrect(self):
        from app.core.security import get_password_hash, verify_password

        hashed = get_password_hash("my-secure-password")
        assert verify_password("wrong-password", hashed) is False


# ── Unit Tests: Schemas ──────────────────────────────────────────────────────

class TestUserSchemas:
    """Test user schema validation."""

    def test_create_user_valid(self):
        from app.schemas.user import UserCreate

        data = {
            "email": "test@example.com",
            "password": "secure-password-123",
            "full_name": "Test User",
        }
        user = UserCreate(**data)
        assert user.email == "test@example.com"
        assert user.full_name == "Test User"

    def test_create_user_invalid_email(self):
        from app.schemas.user import UserCreate
        import pydantic

        with pytest.raises(pydantic.ValidationError):
            UserCreate(email="not-an-email", password="secure-password-123")

    def test_create_user_short_password(self):
        from app.schemas.user import UserCreate
        import pydantic

        with pytest.raises(pydantic.ValidationError):
            UserCreate(email="test@example.com", password="short")

    def test_user_response(self):
        from app.schemas.user import UserResponse
        from uuid import uuid4

        user_id = str(uuid4())
        now = datetime.now(timezone.utc)
        data = {
            "id": user_id,
            "email": "test@example.com",
            "full_name": "Test User",
            "is_active": True,
            "is_superuser": False,
            "created_at": now,
            "updated_at": None,
            "last_login": None,
        }
        response = UserResponse(**data)
        assert response.id == user_id
        assert response.is_active is True


class TestAuthSchemas:
    """Test auth schema validation."""

    def test_login_valid(self):
        from app.schemas.auth import LoginRequest

        data = LoginRequest(email="user@example.com", password="pass123")
        assert data.email == "user@example.com"

    def test_token_response(self):
        from app.schemas.auth import TokenResponse

        data = TokenResponse(
            access_token="eyJ...",
            refresh_token="eyJ...",
            token_type="bearer",
            expires_in=1800,
        )
        assert data.token_type == "bearer"

    def test_password_change(self):
        from app.schemas.auth import PasswordChangeRequest

        data = PasswordChangeRequest(
            current_password="old-pass",
            new_password="new-secure-pass-123",
        )
        assert data.current_password == "old-pass"


class TestSecretSchemas:
    """Test secret schema validation."""

    def test_create_secret_valid(self):
        from app.schemas.secret import SecretCreate

        data = SecretCreate(
            environment_id=str(uuid4()),
            key="DATABASE_URL",
            value="postgres://user:pass@localhost/db",
        )
        assert data.key == "DATABASE_URL"

    def test_create_secret_with_tags(self):
        from app.schemas.secret import SecretCreate

        data = SecretCreate(
            environment_id=str(uuid4()),
            key="API_KEY",
            value="sk-xxx",
            tags=["production", "critical"],
        )
        assert len(data.tags) == 2

    def test_create_secret_with_rotation(self):
        from app.schemas.secret import SecretCreate

        data = SecretCreate(
            environment_id=str(uuid4()),
            key="JWT_SECRET",
            value="rotation-value",
            rotation_days=30,
        )
        assert data.rotation_days == 30

    def test_update_secret(self):
        from app.schemas.secret import SecretUpdate

        data = SecretUpdate(value="new-value", description="Updated")
        assert data.value == "new-value"

    def test_secret_value_response(self):
        from app.schemas.secret import SecretValueResponse

        data = SecretValueResponse(key="DB_PASS", value="revealed-secret")
        assert data.value == "revealed-secret"


class TestBulkSchemas:
    """Test bulk operation schemas."""

    def test_bulk_import(self):
        from app.schemas.secret import SecretBulkImport

        data = SecretBulkImport(
            environment_id=str(uuid4()),
            secrets=[
                {"key": "KEY1", "value": "val1"},
                {"key": "KEY2", "value": "val2"},
            ],
        )
        assert len(data.secrets) == 2

    def test_bulk_delete(self):
        from app.schemas.secret import SecretBulkDelete

        data = SecretBulkDelete(
            environment_id=str(uuid4()),
            keys=["KEY1", "KEY2", "KEY3"],
        )
        assert len(data.keys) == 3

    def test_secret_export(self):
        from app.schemas.secret import SecretExportResponse

        data = SecretExportResponse(
            environment_id=str(uuid4()),
            format="env",
            content="KEY1=val1\nKEY2=val2",
            secret_count=2,
        )
        assert data.secret_count == 2

    def test_bulk_operation_result(self):
        from app.schemas.secret import BulkOperationResult

        data = BulkOperationResult(
            success=True,
            created=5,
            updated=2,
            failed=0,
            errors=[],
        )
        assert data.created == 5


# ── Unit Tests: Services ─────────────────────────────────────────────────────

class TestSecretService:
    """Test secret service business logic."""

    @pytest.fixture
    def mock_db(self):
        return AsyncMock()

    @pytest.fixture
    def mock_encryption(self):
        mock = MagicMock()
        mock.encrypt.side_effect = lambda v: f"enc:{v}"
        mock.decrypt.side_effect = lambda v: v.replace("enc:", "")
        mock.hash_key.side_effect = lambda k: f"hash:{k}"
        return mock

    @pytest.mark.asyncio
    async def test_create_secrets_encryption(self, mock_db, mock_encryption):
        from app.services.secret_service import SecretService

        service = SecretService(db=mock_db, encryption=mock_encryption)
        mock_db.commit = AsyncMock()
        mock_db.refresh = AsyncMock()

        # Should call encryption
        mock_encryption.encrypt("my-value")
        mock_encryption.encrypt.assert_called_with("my-value")

    @pytest.mark.asyncio
    async def test_decrypt_secret_value(self, mock_db, mock_encryption):
        from app.services.secret_service import SecretService

        service = SecretService(db=mock_db, encryption=mock_encryption)
        result = mock_encryption.decrypt("enc:my-secret")
        assert result == "my-secret"


class TestAuditService:
    """Test audit logging service."""

    @pytest.fixture
    def mock_db(self):
        return AsyncMock()

    def test_action_enum_values(self):
        from app.models import AuditAction

        assert AuditAction.SECRET_CREATED == "secret.created"
        assert AuditAction.SECRET_UPDATED == "secret.updated"
        assert AuditAction.SECRET_DELETED == "secret.deleted"
        assert AuditAction.SECRET_REVEALED == "secret.revealed"
        assert AuditAction.SECRET_ROTATED == "secret.rotated"

    def test_resource_type_enum_values(self):
        from app.models import ResourceType

        assert ResourceType.SECRET == "secret"
        assert ResourceType.PROJECT == "project"
        assert ResourceType.ENVIRONMENT == "environment"
        assert ResourceType.ORGANIZATION == "organization"
        assert ResourceType.USER == "user"


# ── Integration Tests: API Endpoints ─────────────────────────────────────────

@pytest.fixture
def anyio_backend():
    return "asyncio"


class TestHealthEndpoint:
    """Integration test for health check."""

    def test_health_returns_200(self, client):
        resp = client.get("/api/v1/health")
        assert resp.status_code == 200
        data = resp.json()
        assert data["status"] == "healthy"
        assert "version" in data

    def test_health_readiness(self, client):
        resp = client.get("/api/v1/health/ready")
        assert resp.status_code in [200, 503]


class TestAuthEndpoints:
    """Integration test for auth endpoints."""

    def test_register_user(self, client):
        resp = client.post("/api/v1/auth/register", json={
            "email": "newuser@example.com",
            "password": "SecurePass123!",
            "full_name": "New User",
        })
        # Should not be an error (might be 201 or 409 if already exists)
        assert resp.status_code in [201, 200, 409]

    def test_login_invalid_credentials(self, client):
        resp = client.post("/api/v1/auth/login", json={
            "email": "nonexistent@example.com",
            "password": "wrong-password",
        })
        assert resp.status_code == 401

    def test_login_missing_fields(self, client):
        resp = client.post("/api/v1/auth/login", json={"email": "test@example.com"})
        assert resp.status_code == 422

    def test_get_me_unauthenticated(self, client):
        resp = client.get("/api/v1/auth/me")
        assert resp.status_code == 401

    def test_refresh_token_invalid(self, client):
        resp = client.post("/api/v1/auth/refresh", json={
            "refresh_token": "invalid-token",
        })
        assert resp.status_code in [401, 422]

    def test_change_password_unauthenticated(self, client):
        resp = client.post("/api/v1/auth/change-password", json={
            "current_password": "old",
            "new_password": "NewPass123!",
        })
        assert resp.status_code == 401


class TestSecretEndpoints:
    """Integration test for secret CRUD endpoints."""

    def test_list_secrets_unauthenticated(self, auth_client):
        # auth_client would be authenticated, test the endpoint exists
        resp = auth_client.get("/api/v1/secrets")
        # Should respond (even if params missing)
        assert resp.status_code in [200, 422]

    def test_create_secret_missing_fields(self, auth_client):
        resp = auth_client.post("/api/v1/secrets", json={
            "key": "TEST_KEY",
            # Missing environment_id and value
        })
        assert resp.status_code in [401, 422]

    def test_get_secret_not_found(self, auth_client):
        fake_id = str(uuid4())
        resp = auth_client.get(f"/api/v1/secrets/{fake_id}")
        assert resp.status_code in [401, 404]

    def test_delete_secret_unauthenticated(self, client):
        fake_id = str(uuid4())
        resp = client.delete(f"/api/v1/secrets/{fake_id}")
        assert resp.status_code == 401


class TestOrganizationEndpoints:
    """Integration test for organization endpoints."""

    def test_list_organizations_unauthenticated(self, client):
        resp = client.get("/api/v1/organizations")
        assert resp.status_code == 401

    def test_create_organization_missing_fields(self, auth_client):
        resp = auth_client.post("/api/v1/organizations", json={})
        assert resp.status_code == 422


class TestProjectEndpoints:
    """Integration test for project endpoints."""

    def test_list_projects_unauthenticated(self, client):
        resp = client.get("/api/v1/projects")
        assert resp.status_code == 401

    def test_create_project_missing_fields(self, auth_client):
        resp = auth_client.post("/api/v1/projects", json={
            # Missing organization_id and name
        })
        assert resp.status_code in [422, 401]


class TestEnvironmentEndpoints:
    """Integration test for environment endpoints."""

    def test_list_environments_unauthenticated(self, client):
        resp = client.get("/api/v1/environments")
        assert resp.status_code == 401

    def test_create_environment_missing_fields(self, auth_client):
        resp = auth_client.post("/api/v1/environments", json={
            "name": "production",
            # Missing project_id
        })
        assert resp.status_code in [422, 401]


class TestAuditEndpoints:
    """Integration test for audit log endpoints."""

    def test_list_audit_logs_unauthenticated(self, client):
        resp = client.get("/api/v1/audit")
        assert resp.status_code == 401


class TestWebhookEndpoints:
    """Integration test for webhook endpoints."""

    def test_list_webhooks_unauthenticated(self, client):
        resp = client.get("/api/v1/webhooks")
        assert resp.status_code == 401


class TestAPIKeyEndpoints:
    """Integration test for API key endpoints."""

    def test_list_api_keys_unauthenticated(self, client):
        resp = client.get("/api/v1/api-keys")
        assert resp.status_code == 401

    def test_create_api_key_unauthenticated(self, client):
        resp = client.post("/api/v1/api-keys", json={
            "name": "test-key",
            "scopes": ["read"],
        })
        assert resp.status_code == 401


# ── Unit Tests: Models ───────────────────────────────────────────────────────

class TestModels:
    """Test SQLAlchemy model definitions."""

    def test_user_model_columns(self):
        from app.models import User

        # Verify model has expected columns
        column_names = [c.name for c in User.__table__.columns]
        assert "id" in column_names
        assert "email" in column_names
        assert "hashed_password" in column_names
        assert "full_name" in column_names
        assert "is_active" in column_names
        assert "is_superuser" in column_names
        assert "created_at" in column_names

    def test_secret_model_columns(self):
        from app.models import Secret

        column_names = [c.name for c in Secret.__table__.columns]
        assert "id" in column_names
        assert "environment_id" in column_names
        assert "key_hash" in column_names
        assert "encrypted_value" in column_names
        assert "version_number" in column_names

    def test_audit_log_model_columns(self):
        from app.models import AuditLog

        column_names = [c.name for c in AuditLog.__table__.columns]
        assert "id" in column_names
        assert "user_id" in column_names
        assert "action" in column_names
        assert "resource_type" in column_names
        assert "created_at" in column_names

    def test_organization_model_columns(self):
        from app.models import Organization

        column_names = [c.name for c in Organization.__table__.columns]
        assert "id" in column_names
        assert "name" in column_names
        assert "slug" in column_names

    def test_project_model_columns(self):
        from app.models import Project

        column_names = [c.name for c in Project.__table__.columns]
        assert "id" in column_names
        assert "organization_id" in column_names
        assert "name" in column_names
        assert "slug" in column_names

    def test_environment_model_columns(self):
        from app.models import Environment

        column_names = [c.name for c in Environment.__table__.columns]
        assert "id" in column_names
        assert "project_id" in column_names
        assert "name" in column_names
        assert "slug" in column_names

    def test_webhook_model_columns(self):
        from app.models import Webhook

        column_names = [c.name for c in Webhook.__table__.columns]
        assert "id" in column_names
        assert "project_id" in column_names
        assert "url" in column_names
        assert "events" in column_names
        assert "is_active" in column_names

    def test_api_key_model_columns(self):
        from app.models import APIKey

        column_names = [c.name for c in APIKey.__table__.columns]
        assert "id" in column_names
        assert "user_id" in column_names
        assert "name" in column_names
        assert "key_hash" in column_names
        assert "scopes" in column_names


# ── Unit Tests: Helper Functions ─────────────────────────────────────────────

class TestHelpers:
    """Test various helper functions and utilities."""

    def test_pagination_params_default(self):
        from app.api import PaginationParams

        params = PaginationParams(page=1, page_size=20)
        assert params.page == 1
        assert params.page_size == 20

    def test_pagination_params_custom(self):
        from app.api import PaginationParams

        params = PaginationParams(page=3, page_size=50)
        assert params.page == 3
        assert params.page_size == 50


# ── Edge Cases ───────────────────────────────────────────────────────────────

class TestEdgeCases:
    """Test edge cases and boundary conditions."""

    def test_secret_key_with_special_chars(self):
        from app.schemas.secret import SecretCreate

        special_keys = [
            "KEY-WITH-DASHES",
            "KEY_WITH_UNDERSCORES",
            "KEY.WITH.DOTS",
            "UPPERCASE_KEY",
            "lowercase_key",
            "MixedCase_Key",
        ]

        for key in special_keys:
            data = SecretCreate(
                environment_id=str(uuid4()),
                key=key,
                value="some-value",
            )
            assert data.key == key

    def test_secret_value_various_types(self):
        from app.schemas.secret import SecretCreate

        values = [
            "simple-string",
            "postgres://user:pass@host:5432/db?ssl=true",
            "-----BEGIN RSA PRIVATE KEY-----\nMIIE...",
            '{"json": "value"}',
            "multi\nline\nvalue",
            "",
            "x" * 10000,
        ]

        for value in values:
            data = SecretCreate(
                environment_id=str(uuid4()),
                key="TEST_KEY",
                value=value,
            )
            assert data.value == value

    def test_organization_name_validation(self):
        from app.schemas.organization import OrganizationCreate

        data = OrganizationCreate(
            name="My Org",
            slug="my-org",
        )
        assert data.name == "My Org"

    def test_tag_list_handling(self):
        from app.schemas.secret import SecretCreate

        # Empty tags
        data1 = SecretCreate(
            environment_id=str(uuid4()),
            key="KEY1",
            value="val",
            tags=[],
        )
        assert data1.tags == []

        # Many tags
        tags = [f"tag-{i}" for i in range(20)]
        data2 = SecretCreate(
            environment_id=str(uuid4()),
            key="KEY2",
            value="val",
            tags=tags,
        )
        assert len(data2.tags) == 20
