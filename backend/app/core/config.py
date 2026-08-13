"""Configuración central de la aplicación (Pydantic Settings).

La configuración se lee de variables de entorno (patrón 12-factor). Los
secretos quedan fuera del código y el mismo build funciona en cualquier entorno.
"""
from __future__ import annotations

from functools import lru_cache
from typing import List

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env", env_file_encoding="utf-8", extra="ignore"
    )

    project_name: str = "EduCore ERP"
    environment: str = "development"
    api_prefix: str = "/api"

    secret_key: str
    jwt_algorithm: str = "HS256"
    access_token_expire_minutes: int = 15
    refresh_token_expire_days: int = 30
    recovery_token_expire_minutes: int = 30

    database_url: str
    redis_url: str = "redis://localhost:6379/0"

    backend_cors_origins: List[str] = ["http://localhost:8000"]

    default_storage_bucket: str = "educore"
    storage_endpoint: str = ""
    storage_key: str = ""
    storage_secret: str = ""
    storage_region: str = "auto"

    rate_limit_per_minute: int = 120

    @property
    def is_production(self) -> bool:
        return self.environment.lower() == "production"


@lru_cache
def get_settings() -> Settings:
    """Singleton de configuración. Evita múltiples parses del .env."""
    return Settings()
