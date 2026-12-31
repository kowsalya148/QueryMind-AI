from functools import lru_cache
from pathlib import Path

from pydantic_settings import BaseSettings, SettingsConfigDict


BASE_DIR = Path(__file__).resolve().parents[3]


class Settings(BaseSettings):

    APP_NAME: str = "QueryMind AI"
    APP_VERSION: str = "1.0.0"
    APP_ENV: str = "development"
    DEBUG: bool = True

    APP_DATABASE_URL: str
    ANALYTICS_DATABASE_URL: str

    LLM_PROVIDER: str = "ollama"
    LLM_MODEL: str = ""
    LLM_BASE_URL: str = "http://localhost:11434"
    LLM_TIMEOUT_SECONDS: int = 30

    MAX_QUERY_ROWS: int = 500
    QUERY_TIMEOUT_SECONDS: int = 5
    MAX_QUESTION_LENGTH: int = 4000

    TOKEN_SECRET: str
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 30

    model_config = SettingsConfigDict(
        env_file=BASE_DIR / ".env",
        env_file_encoding="utf-8",
        extra="ignore"
    )


@lru_cache
def get_settings() -> Settings:
    return Settings()


settings = get_settings()