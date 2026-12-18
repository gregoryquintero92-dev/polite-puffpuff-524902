"""Configuración de tests: BD aislada e inicialización del esquema."""

import os

os.environ.setdefault("DATABASE_URL", "sqlite+aiosqlite:///./test_yaz.db")

import pytest_asyncio  # noqa: E402

from src.db.session import Base, engine, init_db  # noqa: E402


@pytest_asyncio.fixture(autouse=True)
async def _prepare_db():
    await init_db()
    yield
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.drop_all)