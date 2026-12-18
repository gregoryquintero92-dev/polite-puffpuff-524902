"""API de integraciones: capacidades y estado de conexión."""

from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from ..db.session import get_session
from ..integrations import get_connector, list_capabilities
from ..models.orm import Account
from .auth import CurrentUser

router = APIRouter(prefix="/integrations", tags=["integrations"])


@router.get("/capabilities")
async def capabilities() -> dict:
    return {"platforms": list_capabilities()}


@router.get("/{platform}/status")
async def status(
    platform: str,
    user: CurrentUser,
    session: Annotated[AsyncSession, Depends(get_session)],
) -> dict:
    conn = get_connector(platform)
    if not conn:
        raise HTTPException(status_code=404, detail="Plataforma desconocida.")
    acc = await session.scalar(
        select(Account).where(
            Account.user_id == user.id, Account.platform == platform
        )
    )
    real_status = acc.status if acc else "not_connected"
    return {
        "platform": platform,
        "display_name": conn.display_name,
        "status": real_status,
        "verified": real_status == "connected",
        "capabilities": conn.caps.__dict__,
    }