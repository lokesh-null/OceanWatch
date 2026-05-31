"""
OceanWatch — Application Configuration

Centralized settings management using pydantic-settings.
All configuration is loaded from environment variables with sensible defaults.
"""

from functools import lru_cache
from typing import List

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """
    Application-wide configuration.
    Values are loaded from .env file and environment variables.
    """

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
        extra="ignore",
    )

    # ── Application ──────────────────────────────────────────────────────
    APP_NAME: str = "OceanWatch"
    APP_VERSION: str = "1.0.0"
    DEBUG: bool = True
    ENVIRONMENT: str = "development"
    SECRET_KEY: str = "change-me-in-production"
    API_PREFIX: str = "/api/v1"
    ALLOWED_ORIGINS: str = "http://localhost:5173,http://localhost:3000"

    @property
    def cors_origins(self) -> List[str]:
        return [origin.strip() for origin in self.ALLOWED_ORIGINS.split(",")]

    # ── Database ─────────────────────────────────────────────────────────
    # Default: SQLite for zero-dependency dev. Set to PostgreSQL for production.
    DATABASE_URL: str = "sqlite+aiosqlite:///./oceanwatch.db"
    DATABASE_URL_SYNC: str = "sqlite:///./oceanwatch.db"
    USE_SQLITE: bool = True  # Auto-detected; set False when using PostgreSQL
    DB_POOL_SIZE: int = 20
    DB_MAX_OVERFLOW: int = 10
    DB_ECHO: bool = False

    # ── Redis ────────────────────────────────────────────────────────────
    REDIS_URL: str = "redis://localhost:6379/0"
    REDIS_CACHE_TTL: int = 300  # seconds

    # ── JWT ───────────────────────────────────────────────────────────────
    JWT_SECRET_KEY: str = "jwt-secret-change-me"
    JWT_ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 30
    REFRESH_TOKEN_EXPIRE_DAYS: int = 7

    # ── Google OAuth ─────────────────────────────────────────────────────
    GOOGLE_CLIENT_ID: str = ""
    GOOGLE_CLIENT_SECRET: str = ""

    # ── Media Storage ────────────────────────────────────────────────────
    MEDIA_STORAGE_BACKEND: str = "local"  # "local" | "s3"
    AWS_ACCESS_KEY_ID: str = ""
    AWS_SECRET_ACCESS_KEY: str = ""
    AWS_S3_BUCKET: str = "oceanwatch-media"
    AWS_S3_REGION: str = "ap-south-1"
    LOCAL_MEDIA_DIR: str = "./media_uploads"
    MAX_UPLOAD_SIZE_MB: int = 50

    # ── Email (SMTP) ─────────────────────────────────────────────────────
    SMTP_HOST: str = "smtp.gmail.com"
    SMTP_PORT: int = 587
    SMTP_USER: str = ""
    SMTP_PASSWORD: str = ""
    EMAIL_FROM: str = "OceanWatch <noreply@oceanwatch.io>"

    # ── SMS (Twilio placeholder) ─────────────────────────────────────────
    TWILIO_ACCOUNT_SID: str = ""
    TWILIO_AUTH_TOKEN: str = ""
    TWILIO_PHONE_NUMBER: str = ""

    # ── Authority Verification ───────────────────────────────────────────
    APPROVED_AUTHORITY_DOMAINS: str = "gov.in,navy.mil,coastguard.gov,ndma.gov.in,imd.gov.in"

    @property
    def authority_domains(self) -> List[str]:
        return [d.strip() for d in self.APPROVED_AUTHORITY_DOMAINS.split(",")]

    # ── Rate Limiting ────────────────────────────────────────────────────
    RATE_LIMIT_PER_MINUTE: int = 60
    RATE_LIMIT_BURST: int = 10

    # ── Logging ──────────────────────────────────────────────────────────
    LOG_LEVEL: str = "INFO"
    LOG_FORMAT: str = "json"


@lru_cache()
def get_settings() -> Settings:
    """
    Cached settings singleton.
    Call this function to access configuration throughout the application.
    """
    return Settings()
