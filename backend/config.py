"""Configuración del backend, leída de variables de entorno o del archivo .env."""

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Valores configurables de la API."""

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore"
        )
    # Cadena de conexión a PostgreSQL (driver psycopg 3).
    database_url: str

    # Base de datos exclusiva para las pruebas automáticas de la API.
    test_database_url: str

    # Orígenes permitidos para CORS (el frontend web de Flet, por ejemplo).
    cors_origins: list[str] = ["*"]

    # Clave que firma los tokens. Es obligatoria: va en .env o en el entorno (SECRET_KEY).
    secret_key: str = Field(min_length=32)
    token_minutes: int = 720  # lo que dura una sesión
    max_failed_attempts: int = 5  # fallos antes de bloquear la cuenta
    lock_minutes: int = 15

settings = Settings()