"""Generación de enlaces de afiliado REALES desde cuentas conectadas.

Actualmente soporta Temu (vía Impact): lista las campañas unidas, toma la de
Temu y genera un link trackeado con deep-link a una búsqueda de Temu.
"""

import json
import uuid
from typing import Any

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from ..core.crypto import decrypt
from ..integrations.temu import fetch_campaigns, make_tracking_link
from ..models.orm import Account, AffiliateLink, Product

DEFAULT_KEYWORDS = ["gadgets", "hogar", "moda", "deportes", "belleza"]


def _pick_campaign(campaigns: list[dict]) -> dict | None:
    for c in campaigns:
        name = str(c.get("CampaignName", "")).lower()
        if "temu" in name:
            return c
    return campaigns[0] if campaigns else None


async def generate_real_links(
    session: AsyncSession, user_id: str, keywords: list[str] | None = None
) -> dict[str, Any]:
    kws = keywords or DEFAULT_KEYWORDS
    acc = await session.scalar(
        select(Account).where(
            Account.user_id == user_id, Account.platform == "temu"
        )
    )
    if not acc or acc.status != "connected":
        return {"created": 0, "note": "Temu no conectado."}

    creds = json.loads(decrypt(acc.credentials_enc))
    sid = creds.get("account_sid", "")
    token = creds.get("auth_token", "")

    campaigns = await fetch_campaigns(sid, token)
    camp = _pick_campaign(campaigns)
    if not camp:
        return {
            "created": 0,
            "note": "No hay campañas unidas. Únete a un programa en Impact.",
        }

    program_id = str(camp.get("CampaignId", ""))
    camp_name = str(camp.get("CampaignName", ""))
    is_temu = "temu" in camp_name.lower()
    created = 0
    for kw in kws:
        deep = f"https://www.temu.com/search?q={kw}" if is_temu else ""
        link = await make_tracking_link(sid, token, program_id, deep)
        if not link:
            continue
        pid = uuid.uuid4().hex
        product = Product(
            id=pid,
            user_id=user_id,
            platform="temu" if is_temu else camp_name.lower(),
            external_code=program_id,
            title=f"{camp_name} · {kw}",
            url=deep or link,
            price=0.0,
            commission_pct=0.0,
            score=70.0,
            status="selected",
        )
        session.add(product)
        session.add(
            AffiliateLink(
                user_id=user_id,
                product_id=pid,
                platform="temu" if is_temu else camp_name.lower(),
                original_url=deep or link,
                affiliate_url=link,
                status="active",
            )
        )
        created += 1
    await session.commit()
    return {"created": created, "campaign": camp_name}


__all__ = ["generate_real_links"]