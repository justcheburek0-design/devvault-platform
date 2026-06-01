"""DevVault Backend Core Configuration"""
import os
from pydantic_settings import BaseSettings
from functools import lru_cache
from pathlib import Path


class Settings(BaseSettings):
    """Application settings loaded from environment variables."""

    # App
    APP_NAME: str = "DevVault"
    APP_VERSION: str = "1.0.0"
    APP_ENV: str = "production"
    DEBUG: bool = False

    # Database
    DATABASE_URL: str = "sqlite:///./devvault.db"
    DATABASE_ECHO: bool = False

    # Security
    SECRET_KEY: str = "change-me-in-production-use-openssl-rand-hex-32"
    ENCRYPTION_KEY: str = "change-me-32-byte-key-for-aes256-enc"
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 30
    REFRESH_TOKEN_EXPIRE_DAYS: int = 7

    # CORS
    ALLOWED_ORIGINS: list[str] = [
        "http://localhost:3000",
        "http://localhost:5173",
        "http://127.0.0.1:3000",
        "https://devvault.io",
    ]

    # Rate limiting
    RATE_LIMIT_PER_MINUTE: int = 60

    # Webhooks
    WEBHOOK_TIMEOUT: int = 10
    MAX_WEBHOOK_RETRIES: int = 3

    # Secret rotation
    DEFAULT_ROTATION_DAYS: int = 90
    ROTATION_WARNING_DAYS: int = 14

    # Pagination
    DEFAULT_PAGE_SIZE: int = 50
    MAX_PAGE_SIZE: int = 200

    # File uploads
    MAX_FILE_SIZE: int = 1024 * 1024  # 1MB
    ALLOWED_EXTENSIONS: list[str] = [".env", ".json", ".yaml", ".yml", ".toml", ".ini", ".conf"]

    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"
        case_sensitive = True
