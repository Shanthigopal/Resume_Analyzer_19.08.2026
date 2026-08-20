"""Validated runtime configuration."""

from pathlib import Path

from pydantic_settings import BaseSettings, SettingsConfigDict


PROJECT_ROOT = Path(__file__).resolve().parents[2]
ENV_FILES = tuple(
    dict.fromkeys(
        (
            Path.cwd() / ".env",
            PROJECT_ROOT / ".env",
            PROJECT_ROOT.parent / ".env",
        )
    )
)


class Settings(BaseSettings):
    """Application settings loaded from environment variables or .env."""

    model_config = SettingsConfigDict(env_file=ENV_FILES, extra="ignore")

    openai_api_key: str | None = None
    openai_model: str = "gpt-4o-mini"
    database_path: Path = Path("data/app.sqlite3")
    upload_directory: Path = Path("data/uploads")
    report_directory: Path = Path("data/reports")
    log_level: str = "INFO"
