"""Motor de investigación: ingiere candidatos, puntúa y persiste.

Los datos de prueba se etiquetan con source="test" y nunca se presentan como
métricas reales de mercado.
"""

from typing import Any
import uuid

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from ..models.orm import AffiliateLink, Product
from .scoring import ScoreInput, score_product


def evaluate_candidate(cand: dict[str, Any]) -> dict:
    inp = ScoreInput(
        demand=float(cand.get("demand", 0)),
        commission=float(cand.get("commission", 0)),
        conversion=float(cand.get("conversion", 0)),
        competition=float(cand.get("competition", 0)),
        quality=float(cand.get("quality", 0)),
        risk=float(cand.get("risk", 0)),
    )
    result = score_product(inp)
    result["score"] = result["score"]
    return result


async def run_research(
    session: AsyncSession, user_id: str, candidates: list[dict[str, Any]], min_score: float = 50.0
) -> dict:
    selected = 0
    discarded = 0
    for cand in candidates:
        evaluated = evaluate_candidate(cand)
        score = evaluated["score"]
        status = "selected" if score >= min_score else "discarded"
        if status == "selected":
            selected += 1
        else:
            discarded += 1
        product = Product(
            id=uuid.uuid4().hex,
            user_id=user_id,
            platform=str(cand.get("platform", "test")),
            external_code=str(cand.get("external_code", "")),
            title=str(cand.get("title", "")),
            url=str(cand.get("url", "")),
            price=float(cand.get("price", 0)),
            commission_pct=float(cand.get("commission_pct", 0)),
            score=score,
            status=status,
        )
        session.add(product)
        if status == "selected":
            # Enlace de afiliado de prueba, etiquetado como test.
            link = AffiliateLink(
                user_id=user_id,
                product_id=product.id,
                platform=str(cand.get("platform", "test")),
                original_url=str(cand.get("url", "")),
                affiliate_url=str(cand.get("affiliate_url", ""))
                or f"https://test.afiliado.local/{product.id}",
                status="active",
            )
            session.add(link)
    await session.commit()
    return {"selected": selected, "discarded": discarded}


async def list_products(session: AsyncSession, user_id: str) -> list[dict]:
    rows = await session.scalars(
        select(Product).where(Product.user_id == user_id).order_by(Product.score.desc())
    )
    return [
        {
            "id": p.id,
            "platform": p.platform,
            "title": p.title,
            "score": p.score,
            "status": p.status,
            "price": p.price,
            "commission_pct": p.commission_pct,
        }
        for p in rows
    ]


async def list_inbox(session: AsyncSession, user_id: str) -> list[dict]:
    """Bandeja: productos seleccionados con su enlace de afiliado."""
    rows = await session.scalars(
        select(Product)
        .where(Product.user_id == user_id, Product.status == "selected")
        .order_by(Product.score.desc())
    )
    out = []
    for p in rows:
        link = await session.scalar(
            select(AffiliateLink).where(AffiliateLink.product_id == p.id)
        )
        out.append(
            {
                "id": p.id,
                "platform": p.platform,
                "title": p.title,
                "score": p.score,
                "affiliate_url": link.affiliate_url if link else "",
            }
        )
    return out


async def live_search_store(
    session: AsyncSession, user_id: str, query: str, limit: int = 10
) -> tuple[list[dict], str]:
    """Busca productos reales (API pública), aplica el filtro y persiste."""
    from ..integrations.mercadolibre import search_products
    from .filter import get_rules, passes, verify_url

    items, source = await search_products(query, limit)
    rules = await get_rules(session, user_id)
    stored = []
    for it in items:
        sold_value = it.get("sold_quantity")
        sold = float(sold_value or 0)
        price = float(it.get("price") or 0)
        demand = min(1.0, sold / 100.0)
        evaluated = score_product(
            ScoreInput(
                demand=demand,
                commission=0.0,
                conversion=0.0,
                competition=0.5,
                quality=0.5,
                risk=0.8,
            )
        )
        url = str(it.get("url", ""))
        link_ok = await verify_url(url) if rules["require_verifiable"] else True
        ok, reason = passes(
            {
                "price": price,
                "sold_quantity": sold,
                "score": evaluated["score"],
                "commission_pct": None,
            },
            rules,
            link_ok,
        )
        product = Product(
            id=uuid.uuid4().hex,
            user_id=user_id,
            platform=str(it.get("platform", source)),
            external_code=str(it.get("external_code", "")),
            title=str(it.get("title", "")),
            url=url,
            price=price,
            commission_pct=0.0,
            score=evaluated["score"],
            status="selected" if ok else "discarded",
        )
        session.add(product)
        stored.append(
            {
                "id": product.id,
                "title": product.title,
                "price": product.price,
                "currency_id": str(it.get("currency_id") or ""),
                "url": product.url,
                "sold_quantity": int(sold) if sold_value is not None else None,
                "score": product.score,
                "status": product.status,
                "reason": reason,
                "verifiable": link_ok,
            }
        )
    await session.commit()
    return stored, source