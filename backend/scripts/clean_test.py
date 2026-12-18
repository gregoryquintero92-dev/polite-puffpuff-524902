"""Elimina productos y enlaces de prueba (test.afiliado.local)."""

import asyncio

from sqlalchemy import delete, select

from src.db.session import SessionLocal, init_db
from src.models.orm import AffiliateLink, Product


async def main() -> None:
    await init_db()
    async with SessionLocal() as session:
        links = await session.scalars(
            select(AffiliateLink).where(
                AffiliateLink.affiliate_url.like("%test.afiliado.local%")
            )
        )
        ids = [l.product_id for l in links]
        for l in links:
            await session.delete(l)
        if ids:
            await session.execute(
                delete(Product).where(Product.id.in_(ids))
            )
        await session.commit()
        print("Eliminados enlaces de prueba:", len(ids))


if __name__ == "__main__":
    asyncio.run(main())