"""API del gestor de publicaciones."""

from typing import Annotated

from fastapi import APIRouter, Depends
from pydantic import BaseModel
from sqlalchemy.ext.asyncio import AsyncSession

from ..db.session import get_session
from ..services.publishing import list_posts, mark_post, prepare_post
from .auth import CurrentUser

router = APIRouter(prefix="/publish", tags=["publish"])


class PrepareIn(BaseModel):
    channel: str = "instagram"
    content: str = ""
    affiliate_url: str = ""
    campaign_id: str = ""
    creative_id: str = ""


class MarkIn(BaseModel):
    status: str


@router.post("/prepare")
async def prepare(
    body: PrepareIn,
    user: CurrentUser,
    session: Annotated[AsyncSession, Depends(get_session)],
) -> dict:
    return await prepare_post(
        session,
        user.id,
        body.channel,
        body.content,
        body.affiliate_url,
        body.campaign_id,
        body.creative_id,
    )


@router.get("")
async def posts(
    user: CurrentUser,
    session: Annotated[AsyncSession, Depends(get_session)],
) -> list[dict]:
    return await list_posts(session, user.id)


@router.patch("/{post_id}")
async def mark(
    post_id: str,
    body: MarkIn,
    user: CurrentUser,
    session: Annotated[AsyncSession, Depends(get_session)],
) -> dict:
    return await mark_post(session, user.id, post_id, body.status)