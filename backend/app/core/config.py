"""
Application configuration using Pydantic Settings.

Settings are loaded from environment variables and the `.env` file.
All required secrets (JWT_SECRET) must be set in the environment.

PostgreSQL migration path:
    Simply change DATABASE_URL to:
    postgresql+psycopg2://user:password@host/dbname
    No application code changes required.
"""

from __future__ import annotations

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """
    Centralized application configuration.

    All values can be overridden via environment variables.
    The `.env` file is loaded automatically from the working directory.
    """

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=True,
    )

    # ---------------------------------------------------------------------------
    # Application
    # ---------------------------------------------------------------------------

    APP_NAME: str = "Tariff Approval Manager"
    APP_VERSION: str = "1.0.0"
    DEBUG: bool = False

    # ---------------------------------------------------------------------------
    # Database
    # ---------------------------------------------------------------------------

    DATABASE_URL: str = "sqlite:///./tariff_manager.db"
    SQL_ECHO: bool = False  # Set to True to log all SQL in development

    # ---------------------------------------------------------------------------
    # Security / JWT
    # ---------------------------------------------------------------------------

    JWT_SECRET: str  # Required — no default; must be set in .env
    JWT_ALGORITHM: str = "HS256"
    JWT_ACCESS_TOKEN_EXPIRE_MINUTES: int = 480  # 8-hour sessions

    # ---------------------------------------------------------------------------
    # CORS
    # ---------------------------------------------------------------------------

    CORS_ORIGINS: list[str] = [
        "http://localhost:5173",  # Vite dev server default
        "http://localhost:3000",
    ]

    # ---------------------------------------------------------------------------
    # Seeded user passwords (bcrypt-hashed at startup)
    # ---------------------------------------------------------------------------

    SEED_USER_PASSWORD: str = "Password123!"


# ---------------------------------------------------------------------------
# Singleton settings instance — imported everywhere as `from app.core.config import settings`
# ---------------------------------------------------------------------------

settings = Settings()  # type: ignore[call-arg]
