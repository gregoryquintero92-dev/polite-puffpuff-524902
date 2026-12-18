"""Publishing Engine: prepara paquetes de publicación y registra estado.

Modo 1 (siempre disponible): asistido — devuelve texto + enlace listos para
copiar y pegar. La automatización real solo se activa con API oficial y
credenciales verificadas; nunca se simula una publicación.
"""

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from ..models.orm import Post

SUPPORTED_CHANNELS = ["tiktok", "instagram", "facebook", "youtube", "pinterest"]


async def prepare_post(
    session: AsyncSession,
    user_id: str,
    channel: str,
    content: str,
    affiliate_url: str,
    campaign_id: str = "",
    creative_id: str = "",
) -> dict:
    if channel not in SUPPORTED_CHANNELS:
        channel = "instagram"
    post = Post(
        user_id=user_id,
        campaign_id=campaign_id,
        creative_id=creative_id,
        channel=channel,
        status="prepared",
        external_ref="",
    )
    session.add(post)
    await session.commit()
    package = f"{content}\n\n{affiliate_url}".strip()
    return {
        "id": post.id,
        "channel": channel,
        "mode": "assisted",
        "package": package,
        "note": "Publicación asistida: copia y pega el paquete en la red. No se publicó automáticamente.",
    }


async def list_posts(session: AsyncSession, user_id: str) -> list[dict]:
    rows = await session.scalars(
        select(Post).where(Post.user_id == user_id).order_by(Post.created_at.desc())
    )
    return [
        {"id": p.id, "channel": p.channel, "status": p.status, "scheduled_at": p.scheduled_at}
        for p in rows
    ]


async def mark_post(
    session: AsyncSession, user_id: str, post_id: str, status: str
) -> dict:
    post = await session.get(Post, post_id)
    if not post or post.user_id != user_id:
        return {"ok": False, "error": "not_found"}
    post.status = status
    await session.commit()
    return {"ok": True, "id": post.id, "status": post.status}