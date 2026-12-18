"""API del filtro personalizado."""

from typing import Annotated, Any

from fastapi import APIRouter, Depends
from pydantic import BaseModel
from sqlalchemy.ext.asyncio import AsyncSession

from ..db.session import get_session
from ..services.filter import get_rules, save_rules
from .auth import CurrentUser

router = APIRouter(prefix="/filter", tags=["filter"])


class FilterIn(BaseModel):
    min_price: float | None = None
    max_price: float | None = None
    min_sold: float | None = None
    min_score: float | None = None
    commission_min: float | None = None
    commission_max: float | None = None
    require_verifiable: bool | None = None


@router.get("")
async def read(
    user: CurrentUser,
    session: Annotated[AsyncSession, Depends(get_session)],
) -> dict:
    return await get_rules(session, user.id)


@router.put("")
async def update(
    body: FilterIn,
    user: CurrentUser,
    session: Annotated[AsyncSession, Depends(get_session)],
) -> dict[str, Any]:
    rules = {k: v for k, v in body.model_dump().items() if v is not None}
    return await save_rules(session, user.id, rules)