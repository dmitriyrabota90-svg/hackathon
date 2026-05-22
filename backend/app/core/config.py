from functools import lru_cache
from pathlib import Path

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_prefix="PROFPAT_", env_file=".env")

    app_name: str = "ПрофПат AI"
    api_prefix: str = "/api"
    database_url: str = "sqlite:///./backend/storage/profpat_ai.db"
    upload_dir: Path = Field(default=Path("backend/storage/uploads"))
    low_confidence_threshold: float = 0.75


@lru_cache
def get_settings() -> Settings:
    settings = Settings()
    settings.upload_dir.mkdir(parents=True, exist_ok=True)
    return settings
