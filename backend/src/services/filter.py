"""Filtro personalizado: comisiones razonables, precio tope, tendencia y enlaces verificables."""

import json
from datetime import datetime, timezone
from typing import Any

import httpx
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from ..models.orm import FilterConfig

DEFAULT_RULES: dict[str, Any] = {
    "min_price": 5000,
    "max_price": 200000,  # evita cursos irracionales (ej. $2.000.000)
    "min_sold": 20,  # tendencia: mínimo de vendidos
    "min_score": 45,
    "commission_min": 0,  # 0 = sin mínimo definido
    "commission_max": 60,  # comisión razonable (evita >60% sospechoso)
    "require_verifiable": True,
}


async def get_rules(session: AsyncSession, user_id: str) -> dict:
    cfg = await session.scalar(
        select(FilterConfig).where(FilterConfig.user_id == user_id)
    )
    if not cfg:
        return dict(DEFAULT_RULES)
    try:
        return json.loads(cfg.rules or "{}")
    except Exception:
        return dict(DEFAULT_RULES)


async def save_rules(session: AsyncSession, user_id: str, rules: dict) -> dict:
    merged = {**DEFAULT_RULES, **rules}
    cfg = await session.scalar(
        select(FilterConfig).where(FilterConfig.user_id == user_id)
    )
    if cfg:
        cfg.rules = json.dumps(merged, ensure_ascii=False)
        cfg.updated_at = datetime.now(timezone.utc)
    else:
        session.add(
            FilterConfig(
                user_id=user_id, rules=json.dumps(merged, ensure_ascii=False)
            )
        )
    await session.commit()
    return merged


async def verify_url(url: str) -> bool:
    if not url:
        return False
    try:
        async with httpx.AsyncClient(timeout=10.0, follow_redirects=True) as client:
            resp = await client.head(
                url, headers={"User-Agent": "YAZ-Affiliate-AI/0.1"}
            )
            if resp.status_code in (405, 501):  # HEAD no soportado
                resp = await client.get(url)
            return resp.status_code < 400
    except Exception:
        return False


def passes(item: dict, rules: dict, link_ok: bool) -> tuple[bool, str]:
    price = float(item.get("price", 0) or 0)
    sold = float(item.get("sold_quantity", 0) or 0)
    score = float(item.get("score", 0) or 0)
    commission = item.get("commission_pct", None)

    if price and price > float(rules["max_price"]):
        return False, "precio fuera de rango"
    if price and price < float(rules["min_price"]):
        return False, "precio demasiado bajo"
    if sold < float(rules["min_sold"]):
        return False, "sin tendencia (pocos vendidos)"
    if score < float(rules["min_score"]):
        return False, "score bajo"
    if commission is not None:
        c = float(commission)
        if c > 0 and c > float(rules["commission_max"]):
            return False, "comisión irreal (demasiado alta)"
        if c > 0 and c < float(rules["commission_min"]):
            return False, "comisión baja"
    if rules["require_verifiable"] and not link_ok:
        return False, "enlace no verificable"
    return True, "ok"