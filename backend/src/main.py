"""Punto de entrada de YAZ AFFILIATE AI (FastAPI)."""

import asyncio
import logging
import sys
from contextlib import asynccontextmanager
from pathlib import Path

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from sqlalchemy import select

from .api import (
    accounts_router,
    agents_router,
    analytics_router,
    auth_router,
    automation_router,
    creative_router,
    dashboard_router,
    filter_router,
    health_router,
    integrations_router,
    oauth_router,
    publish_router,
    research_router,
)
from .automation import tick
from .core.config import get_settings
from .core.logging import setup_logging
from .db.session import SessionLocal, init_db
from .models.orm import User

setup_logging()
settings = get_settings()
log = logging.getLogger("scheduler")


async def _scheduler(interval_seconds: int = 60) -> None:
    """Programador interno: revisa automatizaciones cada minuto."""
    while True:
        try:
            async with SessionLocal() as session:
                user_ids = await session.scalars(select(User.id))
                for uid in list(user_ids):
                    await tick(session, uid)
        except Exception as exc:  # no detener el bucle por un error puntual
            log.warning("scheduler error: %s", exc)
        await asyncio.sleep(interval_seconds)


@asynccontextmanager
async def lifespan(app: FastAPI):
    await init_db()
    task = asyncio.create_task(_scheduler())
    try:
        yield
    finally:
        task.cancel()


app = FastAPI(
    title="YAZ AFFILIATE AI API",
    version="0.1.0",
    description="Autonomous Affiliate Commerce & Marketing Intelligence Platform",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origin_list,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(health_router, prefix="/api")
app.include_router(auth_router, prefix="/api")
app.include_router(dashboard_router, prefix="/api")
app.include_router(accounts_router, prefix="/api")
app.include_router(integrations_router, prefix="/api")
app.include_router(oauth_router, prefix="/api")
app.include_router(research_router, prefix="/api")
app.include_router(agents_router, prefix="/api")
app.include_router(creative_router, prefix="/api")
app.include_router(publish_router, prefix="/api")
app.include_router(analytics_router, prefix="/api")
app.include_router(automation_router, prefix="/api")
app.include_router(filter_router, prefix="/api")

# Servir el frontend compilado (para el .exe y despliegue).
_DIST = Path(__file__).resolve().parents[2] / "frontend" / "dist"
if getattr(sys, "frozen", False):
    _DIST = Path(sys._MEIPASS) / "frontend" / "dist"  # type: ignore[attr-defined]
if _DIST.is_dir():
    app.mount("/assets", StaticFiles(directory=_DIST / "assets"), name="assets")

    @app.get("/")
    def _index() -> FileResponse:
        return FileResponse(_DIST / "index.html")

    @app.get("/demo")
    def _demo() -> FileResponse:
        return FileResponse(_DIST / "demo.html")