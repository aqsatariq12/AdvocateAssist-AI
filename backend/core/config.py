"""Application settings, read from environment variables / the .env file."""
from functools import lru_cache
from pathlib import Path

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict

ROOT = Path(__file__).resolve().parents[2]


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=ROOT / ".env", extra="ignore", populate_by_name=True)

    # Database. If DB_URL is not set we reuse the DB_URL defined in scripts/agent.py.
    db_url: str | None = Field(default=None, validation_alias="DB_URL")

    # Your existing agent scripts
    scripts_dir: Path = Field(default=ROOT / "scripts", validation_alias="SCRIPTS_DIR")

    # Login throttling (per e-mail + IP, in memory)
    login_max_attempts: int = 5
    login_lock_seconds: int = 60

    # Optional: use a different Gemini model for the matching agent
    matching_model_id: str | None = Field(default=None, validation_alias="MATCHING_MODEL_ID")


@lru_cache
def get_settings() -> Settings:
    return Settings()
