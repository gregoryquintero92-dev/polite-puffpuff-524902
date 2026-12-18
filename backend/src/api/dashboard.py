"""Dashboard: agregados reales desde la base de datos."""

from typing import Annotated, Any

from fastapi import APIRouter, Depends
from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from ..db.session import get_session
from ..models.orm import (
    AffiliateLink,
    Conversion,
    Product,
    Task,
    User,
)
from .auth import current_user

router = APIRouter(prefix="/dashboard", tags=["dashboard"])


@router.get("/summary")
async def summary(
    user: Annotated[User, Depends(current_user)],
    session: Annotated[AsyncSession, Depends(get_session)],
) -> dict[str, Any]:
    uid = user.id

    products = await session.scalar(
        select(func.count()).select_from(Product).where(Product.user_id == uid)
    )
    links = await session.scalar(
        select(func.count()).select_from(AffiliateLink).where(
            AffiliateLink.user_id == uid
        )
    )
    conversions = await session.scalar(
        select(func.count()).select_from(Conversion).where(Conversion.user_id == uid)
    )
    commission_pending = await session.scalar(
        select(func.coalesce(func.sum(Conversion.commission_est), 0.0)).where(
            Conversion.user_id == uid,
            Conversion.commission_status == "pending",
        )
    )
    commission_approved = await session.scalar(
        select(func.coalesce(func.sum(Conversion.commission_est), 0.0)).where(
            Conversion.user_id == uid,
            Conversion.commission_status == "approved",
        )
    )
    tasks_queued = await session.scalar(
        select(func.count()).select_from(Task).where(
            Task.user_id == uid, Task.status == "queued"
        )
    )

    return {
        "products_analyzed": products or 0,
        "affiliate_links": links or 0,
        "conversions": conversions or 0,
        "commission_pending": round(commission_pending or 0.0, 2),
        "commission_approved": round(commission_approved or 0.0, 2),
        "tasks_queued": tasks_queued or 0,
    }