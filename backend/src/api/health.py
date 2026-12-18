"""Endpoints de salud y estado del sistema."""

from typing import Any

from fastapi import APIRouter

from ..core.config import get_settings

router = APIRouter(tags=["health"])


@router.api_route("/health", methods=["GET", "HEAD"])
async def health() -> dict[str, Any]:
    settings = get_settings()
    return {
        "status": "ok",
        "app": "YAZ AFFILIATE AI",
        "version": "0.1.0",
        "env": settings.app_env,
        "ai_provider": settings.ai_provider,
        "autonomy_mode": settings.autonomy_mode,
    }