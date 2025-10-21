from __future__ import annotations

from functools import lru_cache
from pathlib import Path
from typing import List, Optional

from pydantic import BaseSettings, Field, validator


class Settings(BaseSettings):
    app_name: str = "Lead DM Tracker"
    api_prefix: str = "/api"
    version: str = "0.1.0"
    database_url: str = Field(
        default=f"sqlite:///{Path(__file__).resolve().parents[2] / 'lead_tracker.db'}"
    )
    encryption_key: Optional[str] = Field(default=None, env="ENCRYPTION_KEY")
    sync_interval_minutes: int = Field(default=10, ge=5, le=60)
    allowed_origins: List[str] = Field(default_factory=lambda: ["*"])
    oauth_google_client_id: Optional[str] = Field(default=None, env="GOOGLE_CLIENT_ID")
    oauth_google_client_secret: Optional[str] = Field(
        default=None, env="GOOGLE_CLIENT_SECRET"
    )
    oauth_twitter_client_id: Optional[str] = Field(
        default=None, env="TWITTER_CLIENT_ID"
    )
    oauth_twitter_client_secret: Optional[str] = Field(
        default=None, env="TWITTER_CLIENT_SECRET"
    )
    oauth_linkedin_client_id: Optional[str] = Field(
        default=None, env="LINKEDIN_CLIENT_ID"
    )
    oauth_linkedin_client_secret: Optional[str] = Field(
        default=None, env="LINKEDIN_CLIENT_SECRET"
    )
    reminder_timezone: str = Field(default="UTC")

    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"

    @validator("database_url")
    def ensure_sqlite_path(cls, value: str) -> str:
        if value.startswith("sqlite") and "check_same_thread" not in value:
            connector = "&" if "?" in value else "?"
            return f"{value}{connector}check_same_thread=False"
        return value


@lru_cache
def get_settings() -> Settings:
    return Settings()


settings = get_settings()
