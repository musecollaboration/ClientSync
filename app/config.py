"""
Application configuration using Pydantic Settings.
"""
from typing import Optional
from pydantic_settings import BaseSettings
from pydantic import Field


class Settings(BaseSettings):
    """Application settings with environment variable support."""

    # Database
    database_url: str = Field(..., description="AsyncPG database URL")
    database_url_sync: str = Field(..., description="Sync database URL for Alembic")

    # Redis
    redis_url: str = Field(default="redis://localhost:6379/0", description="Redis connection URL")

    # Security
    secret_key: str = Field(..., description="Secret key for JWT tokens")
    algorithm: str = Field(default="HS256", description="JWT algorithm")
    access_token_expire_minutes: int = Field(default=30, description="JWT token expiration")

    # API Keys
    webhook_api_key: str = Field(..., description="API key for webhook authentication")

    # Environment
    environment: str = Field(default="development", description="Environment name")
    debug: bool = Field(default=False, description="Debug mode")

    # Celery
    celery_broker_url: str = Field(..., description="Celery broker URL")
    celery_result_backend: str = Field(..., description="Celery result backend URL")

    # Logging
    log_level: str = Field(default="INFO", description="Logging level")
    log_format: str = Field(default="json", description="Log format: json or text")

    # Cache settings
    cache_ttl_seconds: int = Field(default=300, description="Default cache TTL in seconds")

    class Config:
        env_file = ".env"
        case_sensitive = False


# Global settings instance
settings = Settings()
