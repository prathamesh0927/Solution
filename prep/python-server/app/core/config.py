"""
Configuration Management using Pydantic Settings

This module handles all application configuration, loading from environment variables
and providing type-safe access to settings throughout the application.

Uses Pydantic V2's BaseSettings for automatic validation and type coercion.
"""

from typing import List, Optional
from pydantic import field_validator, PostgresDsn, ValidationInfo
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """
    Application settings loaded from environment variables.
    
    Pydantic automatically loads these from:
    1. Environment variables
    2. .env file (if present)
    3. Default values defined here
    
    All settings are type-validated at startup, failing fast if misconfigured.
    """
    
    # Application Settings
    APP_NAME: str = "Library Management System"
    APP_VERSION: str = "1.0.0"
    DEBUG: bool = False
    ENVIRONMENT: str = "development"
    
    # Server Configuration
    HOST: str = "0.0.0.0"
    PORT: int = 8000
    
    # Database Configuration
    # PostgreSQL connection string format: postgresql://user:password@host:port/db_name
    DATABASE_URL: str = "postgresql://library_user:library_password@localhost:5432/library_db"
    DATABASE_POOL_SIZE: int = 10
    DATABASE_MAX_OVERFLOW: int = 20
    
    # Security Settings
    # SECRET_KEY is critical - must be strong and unique in production
    SECRET_KEY: str = "your-secret-key-change-this-in-production-min-32-chars"
    ALGORITHM: str = "HS256"  # JWT signing algorithm
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 30  # Access token lifetime
    REFRESH_TOKEN_EXPIRE_DAYS: int = 7  # Refresh token lifetime
    
    # CORS (Cross-Origin Resource Sharing) Settings
    # List of origins allowed to make requests to the API
    BACKEND_CORS_ORIGINS: List[str] = ["http://localhost:3000", "http://localhost:8000"]
    
    @field_validator("BACKEND_CORS_ORIGINS", mode="before")
    @classmethod
    def assemble_cors_origins(cls, v: str | List[str]) -> List[str] | str:
        """
        Parse CORS origins from string or list.
        Supports comma-separated string or JSON array in environment variables.
        """
        if isinstance(v, str) and not v.startswith("["):
            return [i.strip() for i in v.split(",")]
        elif isinstance(v, (list, str)):
            return v
        raise ValueError(v)
    
    # Redis Configuration (for caching and rate limiting)
    REDIS_URL: str = "redis://localhost:6379/0"
    
    # Rate Limiting
    RATE_LIMIT_PER_MINUTE: int = 60
    
    # Pagination
    DEFAULT_PAGE_SIZE: int = 20
    MAX_PAGE_SIZE: int = 100
    
    # Logging Configuration
    LOG_LEVEL: str = "INFO"
    LOG_FILE: str = "logs/app.log"
    
    # Email Configuration (optional - for future notifications)
    SMTP_HOST: Optional[str] = None
    SMTP_PORT: int = 587
    SMTP_USER: Optional[str] = None
    SMTP_PASSWORD: Optional[str] = None
    EMAIL_FROM: Optional[str] = None
    
    # File Upload Settings
    MAX_UPLOAD_SIZE: int = 5242880  # 5MB in bytes
    UPLOAD_DIR: str = "uploads"
    
    # Model configuration for Pydantic V2
    model_config = SettingsConfigDict(
        env_file=".env",  # Load from .env file
        env_file_encoding="utf-8",
        case_sensitive=True,  # Environment variables are case-sensitive
        extra="ignore",  # Ignore extra fields in .env
    )
    
    @property
    def database_url_sync(self) -> str:
        """
        Get synchronous database URL for Alembic migrations.
        Converts async postgresql+asyncpg to sync postgresql+psycopg2.
        """
        return self.DATABASE_URL.replace("postgresql+asyncpg://", "postgresql://")


# Global settings instance - singleton pattern
# Instantiated once at module import, shared across the application
settings = Settings()


# Validation: Ensure critical settings are configured in production
if settings.ENVIRONMENT == "production":
    if settings.SECRET_KEY == "your-secret-key-change-this-in-production-min-32-chars":
        raise ValueError(
            "SECRET_KEY must be changed in production! "
            "Generate a secure key with: openssl rand -hex 32"
        )
    if settings.DEBUG:
        raise ValueError("DEBUG must be False in production!")
