"""
KIRA Configuration Module.
Loads environment variables and exposes typed application settings.
"""

from pathlib import Path
from typing import List, Union
from pydantic import Field, field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict
import json


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    # General App Config
    APP_NAME: str = "KIRA"
    APP_FULL_NAME: str = "KIRA — Evidence-First Autonomous AI Task Agent"
    APP_VERSION: str = "1.0.0"
    APP_ENV: str = "development"
    DEBUG: bool = True
    HOST: str = "0.0.0.0"
    PORT: int = 8000

    # CORS
    CORS_ORIGINS: Union[List[str], str] = [
        "http://localhost:3000",
        "http://127.0.0.1:3000",
    ]

    @field_validator("CORS_ORIGINS", mode="before")
    @classmethod
    def assemble_cors_origins(cls, v: Union[str, List[str]]) -> List[str]:
        if isinstance(v, str):
            try:
                parsed = json.loads(v)
                if isinstance(parsed, list):
                    return parsed
            except Exception:
                return [origin.strip() for origin in v.split(",") if origin.strip()]
        elif isinstance(v, list):
            return v
        return ["*"]

    # Database Settings
    # Default is SQLite async for zero-dependency local dev; can be switched to PostgreSQL
    DATABASE_URL: str = "sqlite+aiosqlite:///./data/kira.db"
    DATABASE_ECHO: bool = False

    # LLM Settings
    DEFAULT_LLM_PROVIDER: str = "groq"
    GROQ_API_KEY: str = ""
    GROQ_DEFAULT_MODEL: str = "llama-3.3-70b-versatile"
    GROQ_FAST_MODEL: str = "llama-3.1-8b-instant"
    GROQ_TEMPERATURE: float = 0.1
    GROQ_MAX_TOKENS: int = 4096
    GROQ_TIMEOUT_SECONDS: int = 60

    OPENAI_API_KEY: str = ""
    OPENAI_DEFAULT_MODEL: str = "gpt-4o"

    # Embeddings
    EMBEDDING_PROVIDER: str = "local"  # "local", "groq", "openai"
    EMBEDDING_DIMENSION: int = 384
    EMBEDDING_API_KEY: str = ""

    # Search Tool Settings
    SEARCH_PROVIDER: str = "duckduckgo"
    TAVILY_API_KEY: str = ""
    SERPAPI_API_KEY: str = ""

    # GitHub Tool
    GITHUB_TOKEN: str = ""

    # SMTP Email Settings
    SMTP_HOST: str = ""
    SMTP_PORT: int = 587
    SMTP_USER: str = ""
    SMTP_PASSWORD: str = ""
    SMTP_FROM: str = "kira-agent@localhost"
    SMTP_USE_TLS: bool = True

    # Execution Bounds & Safety
    PYTHON_EXECUTION_TIMEOUT_SECONDS: int = 15
    PYTHON_MAX_MEMORY_MB: int = 256
    MAX_AGENT_STEPS: int = 15
    MAX_RECOVERY_RETRIES: int = 3

    # Storage Settings
    STORAGE_LOCAL_DIR: str = "./storage"
    UPLOAD_MAX_BYTES: int = 26_214_400  # 25 MB

    @property
    def uploads_dir(self) -> Path:
        p = Path(self.STORAGE_LOCAL_DIR) / "uploads"
        p.mkdir(parents=True, exist_ok=True)
        return p

    @property
    def artifacts_dir(self) -> Path:
        p = Path(self.STORAGE_LOCAL_DIR) / "artifacts"
        p.mkdir(parents=True, exist_ok=True)
        return p

    @property
    def is_postgres(self) -> bool:
        return self.DATABASE_URL.startswith("postgresql")


settings = Settings()
