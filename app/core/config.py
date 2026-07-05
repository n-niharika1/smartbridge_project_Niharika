"""Application configuration.

Loads settings from environment variables / `.env` using pydantic-settings so that
no secret or environment-specific value is ever hard-coded in the codebase.
"""
from __future__ import annotations

from functools import lru_cache
from typing import List

from pydantic import field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Strongly-typed, environment-driven application settings."""

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=True,
        extra="ignore",
    )

    # ---- Application ----
    PROJECT_NAME: str = "FinRelief AI"
    API_VERSION: str = "0.1.0"
    LOG_LEVEL: str = "INFO"

    # ---- Database ----
    DATABASE_URL: str = "sqlite:///./finrelief.db"

    # ---- Security ----
    SECRET_KEY: str = "insecure-dev-secret-change-me"
    ALGORITHM: str = "HS256"
    # 120-minute secure session per SRS Epic 5 (Performance & Secure Session Mgmt).
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 120

    # ---- AI (Google Gemini) ----
    GOOGLE_API_KEY: str = ""
    GEMINI_MODEL: str = "gemini-2.5-flash"

    # ---- CORS ----
    # Explicit allowed origins. The production Vercel domain is included by
    # default so the deployed frontend works even if BACKEND_CORS_ORIGINS is
    # not set on the backend host. Override via the env var to add more.
    BACKEND_CORS_ORIGINS: List[str] = [
        "http://localhost:5173",
        "http://localhost:5174",
        "https://smartbridge1.vercel.app",
    ]
    # Regex allowing a family of origins (Vercel preview + production URLs).
    # Matches any https://<something>.vercel.app so preview builds work too.
    CORS_ORIGIN_REGEX: str = r"https://[a-zA-Z0-9-]+(\.[a-zA-Z0-9-]+)*\.vercel\.app"

    @field_validator("BACKEND_CORS_ORIGINS", mode="before")
    @classmethod
    def _assemble_cors_origins(cls, value: object) -> object:
        """Allow CORS origins to be supplied as a comma-separated string or JSON list."""
        if isinstance(value, str) and not value.startswith("["):
            return [origin.strip() for origin in value.split(",") if origin.strip()]
        return value

    @property
    def is_sqlite(self) -> bool:
        """Whether the configured database is SQLite (affects connect args)."""
        return self.DATABASE_URL.startswith("sqlite")

    @property
    def gemini_enabled(self) -> bool:
        """Whether a Gemini API key is configured; if not, the fallback engine is used."""
        return bool(self.GOOGLE_API_KEY.strip())


@lru_cache
def get_settings() -> Settings:
    """Return a cached singleton `Settings` instance."""
    return Settings()


settings = get_settings()
