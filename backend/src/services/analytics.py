"""Analítica y comisiones: agregados reales desde la BD.

Distingue comisiones estimadas, pendientes, aprobadas y pagadas. Nunca presenta
comisiones pendientes como dinero cobrado.
"""

from typing import Any

from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from ..models.orm import Click, Commission, Conversion, Expense


async def analytics_summary(session: AsyncSession, user_id: str) -> dict[str, Any]:
    clicks = await session.scalar(
        select(func.count()).select_from(Click).where(Click.user_id == user_id)
    )
    conversions = await session.scalar(
        select(func.count()).select_from(Conversion).where(Conversion.user_id == user_id)
    )
    est = await session.scalar(
        select(func.coalesce(func.sum(Conversion.commission_est), 0.0)).where(
            Conversion.user_id == user_id
        )
    )
    expenses = await session.scalar(
        select(func.coalesce(func.sum(Expense.amount), 0.0)).where(
            Expense.user_id == user_id
        )
    )
    by_status: dict[str, float] = {}
    rows = await session.execute(
        select(Commission.status, func.coalesce(func.sum(Commission.amount), 0.0))
        .where(Commission.user_id == user_id)
        .group_by(Commission.status)
    )
    for status, total in rows.all():
        by_status[status] = round(float(total), 2)

    approved = by_status.get("approved", 0.0)
    paid = by_status.get("paid", 0.0)
    pending = by_status.get("pending", 0.0)
    net_est = round(approved + paid - float(expenses or 0.0), 2)

    return {
        "clicks": clicks or 0,
        "conversions": conversions or 0,
        "commission_estimated": round(float(est or 0.0), 2),
        "commission_pending": pending,
        "commission_approved": approved,
        "commission_paid": paid,
        "expenses": round(float(expenses or 0.0), 2),
        "net_estimated": net_est,
    }