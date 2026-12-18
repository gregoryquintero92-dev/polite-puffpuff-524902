"""Normalización de URLs PostgreSQL para despliegues administrados."""

from src.core.config import Settings, normalize_database_url


def test_render_postgres_urls_use_asyncpg_driver():
    assert normalize_database_url("postgres://user:pass@db.example/yaz") == (
        "postgresql+asyncpg://user:pass@db.example/yaz"
    )
    assert normalize_database_url("postgresql://user:pass@db.example/yaz") == (
        "postgresql+asyncpg://user:pass@db.example/yaz"
    )


def test_settings_validator_preserves_async_and_sqlite_urls():
    settings = Settings(database_url="sqlite+aiosqlite:///./local.db")
    assert settings.database_url == "sqlite+aiosqlite:///./local.db"

    settings = Settings(database_url="postgresql+asyncpg://user:pass@db.example/yaz")
    assert settings.database_url == "postgresql+asyncpg://user:pass@db.example/yaz"
