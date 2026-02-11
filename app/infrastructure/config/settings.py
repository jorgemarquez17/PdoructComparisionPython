"""
Configuración de la aplicación.

Usa pydantic-settings para cargar variables de entorno.
"""
from __future__ import annotations

from functools import lru_cache

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Configuración global de la aplicación cargada desde .env."""

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
    )

    # Application
    app_name: str = "product-comparison-api"
    app_version: str = "1.0.0"
    app_env: str = "development"
    debug: bool = True

    # Server
    host: str = "0.0.0.0"
    port: int = 8000

    # Database
    db_host: str = "localhost"
    db_port: int = 3306
    db_name: str = "product_comparison_db"
    db_user: str = "root"
    db_password: str = "rootpassword"
    db_pool_size: int = 10
    db_max_overflow: int = 20

    # AWS
    aws_region: str = "us-east-1"
    aws_lambda_function_name: str = "product-comparison-api"

    @property
    def database_url(self) -> str:
        """Construye la URL de conexión a la base de datos MySQL."""
        return (
            f"mysql+pymysql://{self.db_user}:{self.db_password}"
            f"@{self.db_host}:{self.db_port}/{self.db_name}"
            f"?charset=utf8mb4"
        )

    @property
    def async_database_url(self) -> str:
        """URL para uso con async (aiomysql)."""
        return self.database_url

    @property
    def is_production(self) -> bool:
        return self.app_env == "production"

    @property
    def is_development(self) -> bool:
        return self.app_env == "development"


@lru_cache()
def get_settings() -> Settings:
    """Singleton de configuración."""
    return Settings()
