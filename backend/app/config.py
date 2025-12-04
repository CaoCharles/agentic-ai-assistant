"""Application configuration."""
from pydantic_settings import BaseSettings
from functools import lru_cache


class Settings(BaseSettings):
    """Application settings."""

    # Anthropic
    anthropic_api_key: str = ""

    # Application
    app_name: str = "ReAct AI Assistant"
    debug: bool = True
    host: str = "0.0.0.0"
    port: int = 8000

    # Database
    database_url: str = "sqlite+aiosqlite:///./data/assistant.db"

    # WebSocket
    ws_heartbeat_interval: int = 30

    # Scheduler
    scheduler_timezone: str = "Asia/Taipei"

    # ReAct Engine
    max_react_iterations: int = 10
    default_model: str = "claude-sonnet-4-20250514"

    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"


@lru_cache()
def get_settings() -> Settings:
    """Get cached settings instance."""
    return Settings()
