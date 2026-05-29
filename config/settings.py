"""Application settings via pydantic-settings."""
from typing import Optional

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    OPENAI_API_KEY: Optional[str] = None
    OPENAI_MODEL: str = "gpt-4o-mini"
    OPENAI_BASE_URL: Optional[str] = None

    DATABASE_URL: str = "sqlite+aiosqlite:///./data/hub.db"
    CHROMA_PERSIST_DIR: str = "./data/chroma"
    LOG_DIR: str = "./logs"

    API_HOST: str = "0.0.0.0"
    API_PORT: int = 8000

    DISCORD_TOKEN: Optional[str] = None
    TIMEZONE: str = "UTC"

    SHORT_TERM_BUFFER: int = 12
    LONG_TERM_TOPK: int = 4


settings = Settings()
