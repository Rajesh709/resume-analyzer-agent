from pydantic_settings import BaseSettings, SettingsConfigDict
from pydantic import Field
from typing import Optional


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    # OpenAI
    openai_api_key: str = Field(..., alias="OPENAI_API_KEY")
    openai_model: str = Field("gpt-4o-mini", alias="OPENAI_MODEL")

    # Redis
    redis_host: str = Field("localhost", alias="REDIS_HOST")
    redis_port: int = Field(6379, alias="REDIS_PORT")
    redis_password: Optional[str] = Field(None, alias="REDIS_PASSWORD")
    redis_db: int = Field(0, alias="REDIS_DB")
    redis_ttl: int = Field(3600, alias="REDIS_TTL")

    # App
    app_env: str = Field("development", alias="APP_ENV")
    app_host: str = Field("0.0.0.0", alias="APP_HOST")
    app_port: int = Field(8002, alias="APP_PORT")
    log_level: str = Field("INFO", alias="LOG_LEVEL")
    streamlit_port: int = Field(8502, alias="STREAMLIT_PORT")
    backend_url: str = Field("http://localhost:8002", alias="BACKEND_URL")

    # Upload
    max_file_size_mb: int = Field(10, alias="MAX_FILE_SIZE_MB")
    upload_dir: str = Field("uploads", alias="UPLOAD_DIR")


_settings: Optional[Settings] = None


def get_settings() -> Settings:
    global _settings
    if _settings is None:
        _settings = Settings()
    return _settings
