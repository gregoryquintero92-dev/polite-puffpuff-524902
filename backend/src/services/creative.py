"""Creative Studio: genera material promocional con plantillas por plataforma.

Reglas: no inventa características/descuentos/testimonios; incluye divulgación
de afiliación; marca el contenido como generado por IA.
"""

from typing import Any

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from ..ai.base import get_provider
from ..models.orm import Creative

DISCLOSURE = "Contenido generado por IA. Incluye enlace de afiliado."

TEMPLATES: dict[str, str] = {
    "tiktok": "Título corto (≤150 car), gancho en 3 s, CTA y hashtags.",
    "instagram": "Descripción con problema→solución, 3-5 hashtags, CTA.",
    "facebook": "Texto persuasivo breve + enlace + divulgación.",
    "youtube": "Título ≤70 car, descripción con capítulos y divulgación.",
    "pinterest": "Título con keywords + descripción + enlace.",
}


def _fallback(product: dict[str, Any], platform: str) -> str:
    title = product.get("title", "Producto")
    tmpl = TEMPLATES.get(platform, TEMPLATES["instagram"])
    return f"{title}\nPlantilla ({platform}): {tmpl}\n{DISCLOSURE}"


async def generate_creative(
    session: AsyncSession,
    user_id: str,
    product: dict[str, Any],
    platform: str,
    campaign_id: str = "",
) -> dict:
    text = ""
    llm_note = ""
    try:
        provider = get_provider()
        system = (
            "Eres Creative Studio. Genera copy publicitario honesto. No inventes "
            "características, descuentos, resultados ni testimonios. Incluye la "
            f"divulgación: '{DISCLOSURE}'. Formato: {TEMPLATES.get(platform, '')}"
        )
        user_msg = (
            f"Producto: {product.get('title', '')}. "
            f"Descripción: {product.get('description', '')}. "
            f"Plataforma: {platform}."
        )
        text = await provider.chat(system, user_msg)
    except Exception as exc:
        llm_note = f"LLM no disponible: {exc}. Se usa plantilla determinista."
        text = _fallback(product, platform)

    creative = Creative(
        user_id=user_id,
        campaign_id=campaign_id,
        kind="text",
        content=text,
        status="generated",
    )
    session.add(creative)
    await session.commit()
    return {
        "id": creative.id,
        "platform": platform,
        "content": text,
        "disclosure": DISCLOSURE,
        "llm_note": llm_note,
    }


async def list_creatives(session: AsyncSession, user_id: str) -> list[dict]:
    rows = await session.scalars(
        select(Creative).where(Creative.user_id == user_id).order_by(Creative.created_at.desc())
    )
    return [
        {"id": c.id, "kind": c.kind, "status": c.status, "content": c.content}
        for c in rows
    ]