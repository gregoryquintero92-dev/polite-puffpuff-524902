"""API de automatización autónoma."""

from typing import Annotated, Any

from fastapi import APIRouter, Depends
from pydantic import BaseModel
from sqlalchemy.ext.asyncio import AsyncSession

from ..automation import (
    create_automation,
    is_killed,
    list_automations,
    process_queue,
    set_kill_switch,
    tick,
    toggle_automation,
)
from ..db.session import get_session
from .auth import CurrentUser, require_role

router = APIRouter(prefix="/automation", tags=["automation"])


class CreateIn(BaseModel):
    name: str = ""
    mode: str = "assisted"
    rules: dict[str, Any] = {}


class ToggleIn(BaseModel):
    enabled: bool


@router.get("")
async def autos(
    user: CurrentUser,
    session: Annotated[AsyncSession, Depends(get_session)],
) -> dict:
    return {"automations": await list_automations(session, user.id), "killed": is_killed()}


@router.post("")
async def create(
    body: CreateIn,
    user: CurrentUser,
    session: Annotated[AsyncSession, Depends(get_session)],
) -> dict:
    return await create_automation(session, user.id, body.name, body.mode, body.rules)


@router.patch("/{auto_id}")
async def toggle(
    auto_id: str,
    body: ToggleIn,
    user: CurrentUser,
    session: Annotated[AsyncSession, Depends(get_session)],
) -> dict:
    return await toggle_automation(session, user.id, auto_id, body.enabled)


@router.post("/run-once")
async def run_once(
    user: CurrentUser,
    session: Annotated[AsyncSession, Depends(get_session)],
) -> dict:
    return await process_queue(session, user.id)


@router.post("/tick")
async def run_tick(
    user: CurrentUser,
    session: Annotated[AsyncSession, Depends(get_session)],
) -> dict:
    return await tick(session, user.id)


@router.post("/kill-switch")
async def kill_switch(
    user: Annotated[Any, Depends(require_role("owner"))],
    active: bool = True,
) -> dict:
    set_kill_switch(active)
    return {"killed": is_killed()}