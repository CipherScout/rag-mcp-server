"""Configuration helpers for the FastMCP backend."""

from __future__ import annotations

from functools import lru_cache
from pathlib import Path
from typing import Final

from pydantic import Field
from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    """Application settings sourced from environment variables.

    Only a minimal subset is defined for scaffolding; future stories will
    extend these values as new infrastructure components come online.
    """

    database_url: str = Field(
        default="postgresql+psycopg://postgres:postgres@localhost:5432/rag_mcp",
        description="SQLAlchemy-compatible database URL",
    )
    ollama_url: str = Field(
        default="http://host.docker.internal:11434",
        description="Base URL for the local Ollama service",
    )

    class Config:
        env_file = Path(__file__).parent.parent / ".env"
        env_prefix: Final[str] = ""
        extra = "ignore"


@lru_cache(maxsize=1)
def get_settings() -> Settings:
    """Return singleton settings instance."""

    return Settings()
