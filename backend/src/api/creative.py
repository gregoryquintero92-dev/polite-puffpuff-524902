"""API del Creative Studio."""

from typing import Annotated, Any

from fastapi import APIRouter, Depends
from pydantic import BaseModel
from sqlalchemy.ext.asyncio import AsyncSession

from ..db.session import get_session
from ..services.creative import generate_creative, list_creatives
from .auth import CurrentUser

router = APIRouter(prefix="/creative", tags=["creative"])


class ProductIn(BaseModel):
    title: str = ""
    description: str = ""


class GenerateIn(BaseModel):
    product: ProductIn
    platform: str = "instagram"
    campaign_id: str = ""


@router.post("/generate")
async def generate(
    body: GenerateIn,
    user: CurrentUser,
    session: Annotated[AsyncSession, Depends(get_session)],
) -> dict[str, Any]:
    return await generate_creative(
        session, user.id, body.product.model_dump(), body.platform, body.campaign_id
    )


@router.get("")
async def creatives(
    user: CurrentUser,
    session: Annotated[AsyncSession, Depends(get_session)],
) -> list[dict]:
    return await list_creatives(session, user.id)