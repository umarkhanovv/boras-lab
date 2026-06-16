"""Application configuration using pydantic-settings.

This module defines a ``Settings`` class that reads environment variables from a
``.env`` file (or the process environment) and provides convenient typed access
to configuration values. The ``get_settings`` function returns a cached instance
so the settings are constructed only once per process.
"""

from __future__ import annotations

import json
from functools import lru_cache
from pathlib import Path
from typing import List

from pydantic import Field, ValidationError, validator
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    # Core settings
    DATABASE_URL: str = Field(default="sqlite+aiosqlite:///./test.db", env="DATABASE_URL")
    REDIS_URL: str = Field(default="redis://localhost:6379/0", env="REDIS_URL")
    SECRET_KEY: str = Field(default="testsecret", env="SECRET_KEY")
    ALGORITHM: str = Field(default="HS256", env="ALGORITHM")
    ACCESS_TOKEN_EXPIRE_MINUTES: int = Field(default=15, env="ACCESS_TOKEN_EXPIRE_MINUTES")
    REFRESH_TOKEN_EXPIRE_DAYS: int = Field(default=7, env="REFRESH_TOKEN_EXPIRE_DAYS")

    # Environment flags
    ENVIRONMENT: str = Field(default="development", env="ENVIRONMENT")
    DEBUG: bool = Field(default=True, env="DEBUG")

    # CORS configuration – stored as JSON literal in env
    CORS_ORIGINS: List[str] = Field(default_factory=list, env="CORS_ORIGINS")

    # File upload limits
    MAX_CV_FILE_SIZE_MB: int = Field(default=5, env="MAX_CV_FILE_SIZE_MB")
    UPLOAD_DIR: str = Field(default="./uploads", env="UPLOAD_DIR")

    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8")

    @validator("CORS_ORIGINS", pre=True)
    def _parse_json_list(cls, v: str | List[str]) -> List[str]:
        """Accept a JSON string or a Python list for CORS origins.

        The environment variable is typically defined as JSON (e.g.
        ``["http://localhost:3000"]``).  When the value is already a list we
        return it unchanged; otherwise we attempt to ``json.loads`` the string.
        """
        if isinstance(v, list):
            return v
        try:
            return json.loads(v)
        except Exception as exc:  # pragma: no cover – defensive
            raise ValidationError(f"CORS_ORIGINS must be a JSON list: {exc}")

    @property
    def is_development(self) -> bool:
        """Convenient flag used throughout the codebase.

        Returns ``True`` when ``ENVIRONMENT`` is set to ``development`` (case‑insensitive).
        """
        return self.ENVIRONMENT.lower() == "development"


@lru_cache()
def get_settings() -> Settings:
    """Return a cached ``Settings`` instance.

    ``lru_cache`` guarantees the object is created only once per process, which
    mirrors the singleton pattern typically used for configuration.
    """
    return Settings()
