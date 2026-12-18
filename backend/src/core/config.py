"""Configuración centralizada (pydantic-settings).

La base de datos y el secreto JWT se guardan en una ruta ESTABLE
(%APPDATA%/YAZ-AFFILIATE-AI) para que el .exe no "olvide" cuentas al
cambiar el directorio de trabajo entre arranques.
"""

import os
import secrets
from functools import lru_cache
from pathlib import Path

from pydantic import field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


def _base_dir() -> Path:
    """Directorio estable para datos persistente (BD + secreto)."""
    appdata = os.environ.get("APPDATA")
    if appdata:
        base = Path(appdata) / "YAZ-AFFILIATE-AI"
    else:
        base = Path(__file__).resolve().parents[2] / "data"
    base.mkdir(parents=True, exist_ok=True)
    return base


_BASE = _base_dir()


def get_data_dir() -> Path:
    """Ruta local de datos persistentes (BD, clave y kill switch)."""
    return _BASE


def _load_or_create_secret() -> str:
    """Secreto JWT persistente; se genera una vez y se reutiliza."""
    key_file = _BASE / "secret.key"
    if key_file.exists():
        return key_file.read_text(encoding="utf-8").strip()
    secret = secrets.token_urlsafe(48)
    key_file.write_text(secret, encoding="utf-8")
    return secret


def normalize_database_url(value: str) -> str:
    """Convierte URLs de Render/Postgres al driver async requerido por SQLAlchemy."""
    if value.startswith("postgres://"):
        return "postgresql+asyncpg://" + value[len("postgres://") :]
    if value.startswith("postgresql://"):
        return "postgresql+asyncpg://" + value[len("postgresql://") :]
    return value


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    app_env: str = "development"
    app_host: str = "127.0.0.1"
    app_port: int = 8000
    cors_origins: str = "http://localhost:5173,http://localhost:5174,http://127.0.0.1:8000"

    secret_key: str = _load_or_create_secret()
    access_token_expire_minutes: int = 120

    mercadolibre_app_id: str = ""
    mercadolibre_client_secret: str = ""
    mercadolibre_redirect_uri: str = ""

    database_url: str = f"sqlite+aiosqlite:///{(_BASE / 'yaz.db').as_posix()}"

    ai_provider: str = "ollama"
    ollama_host: str = "http://127.0.0.1:11434"
    ollama_model: str = "qwen2.5:1.5b"

    autonomy_mode: str = "assisted"

    @field_validator("database_url", mode="before")
    @classmethod
    def _normalize_database_url(cls, value: str) -> str:
        return normalize_database_url(value)

    @property
    def cors_origin_list(self) -> list[str]:
        return [o.strip() for o in self.cors_origins.split(",") if o.strip()]


@lru_cache
def get_settings() -> Settings:
    return Settings()