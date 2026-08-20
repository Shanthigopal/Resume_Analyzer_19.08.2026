"""Validated runtime configuration."""

from pathlib import Path

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Application settings loaded from environment variables or .env."""

    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    openai_api_key: str | None = None
    openai_model: str = "gpt-4o-mini"
    database_path: Path = Path("data/app.sqlite3")
    upload_directory: Path = Path("data/uploads")
    report_directory: Path = Path("data/reports")
    log_level: str = "INFO"
