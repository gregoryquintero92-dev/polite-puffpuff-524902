"""API de investigación de afiliados y comparación de dropshipping."""

from typing import Annotated, Any, Literal

import httpx
from fastapi import APIRouter, Depends, HTTPException, Query
from pydantic import BaseModel, Field
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from ..core.time import utc_now_naive
from ..db.session import get_session
from ..models.orm import SupplierCatalogItem
from ..services.pet_dropshipping import compare_pet_product
from ..services.research import (
    live_search_store,
    list_inbox,
    list_products,
    run_research,
)
from .auth import CurrentUser

router = APIRouter(prefix="/research", tags=["research"])


class Candidate(BaseModel):
    platform: str = "test"
    external_code: str = ""
    title: str = ""
    url: str = ""
    price: float = 0
    commission_pct: float = 0
    demand: float = 0
    commission: float = 0
    conversion: float = 0
    competition: float = 0
    quality: float = 0
    risk: float = 0


class ResearchIn(BaseModel):
    candidates: list[Candidate]
    min_score: float = 50.0
    source: str = "test"


class PetCatalogItemIn(BaseModel):
    name: str = Field(min_length=2, max_length=300)
    category: Literal["perros", "gatos"]
    supplier: str = Field(default="Dropi", min_length=1, max_length=80)
    supplier_cost_clp: int = Field(ge=0)
    supplier_shipping_clp: int | None = Field(default=None, ge=0)
    stock: int | None = Field(default=None, ge=0)
    dispatch_days: int | None = Field(default=None, ge=0, le=365)
    source_url: str = Field(default="", max_length=1500)


class PetCatalogImportIn(BaseModel):
    items: list[PetCatalogItemIn] = Field(min_length=1, max_length=500)


class PetCompareIn(PetCatalogItemIn):
    query: str | None = Field(default=None, max_length=120)
    sale_price_clp: int | None = Field(default=None, gt=0)
    marketplace_fee_pct: float = Field(default=0, ge=0, le=100)
    return_reserve_pct: float = Field(default=0, ge=0, le=100)
    advertising_cost_clp: int = Field(default=0, ge=0)


def _catalog_dict(item: SupplierCatalogItem) -> dict[str, Any]:
    return {
        "id": item.id,
        "name": item.name,
        "category": item.category,
        "supplier": item.supplier,
        "supplier_cost_clp": item.supplier_cost_clp,
        "supplier_shipping_clp": item.supplier_shipping_clp,
        "stock": item.stock,
        "dispatch_days": item.dispatch_days,
        "source_url": item.source_url,
        "imported_at": item.imported_at.isoformat() if item.imported_at else None,
    }


@router.post("/run")
async def run(
    body: ResearchIn,
    user: CurrentUser,
    session: Annotated[AsyncSession, Depends(get_session)],
) -> dict[str, Any]:
    cands = [c.model_dump() for c in body.candidates]
    result = await run_research(session, user.id, cands, body.min_score)
    result["source"] = body.source
    return result


@router.get("/products")
async def products(
    user: CurrentUser,
    session: Annotated[AsyncSession, Depends(get_session)],
) -> list[dict]:
    return await list_products(session, user.id)


@router.get("/inbox")
async def inbox(
    user: CurrentUser,
    session: Annotated[AsyncSession, Depends(get_session)],
) -> list[dict]:
    return await list_inbox(session, user.id)


@router.post("/real-links")
async def real_links(
    user: CurrentUser,
    session: Annotated[AsyncSession, Depends(get_session)],
) -> dict[str, Any]:
    from ..services.real_links import generate_real_links

    return await generate_real_links(session, user.id)


@router.post("/search-live")
async def search_live(
    user: CurrentUser,
    session: Annotated[AsyncSession, Depends(get_session)],
    q: str = "arenero gato",
    limit: int = Query(default=10, ge=1, le=30),
) -> dict:
    try:
        items, source = await live_search_store(session, user.id, q, limit)
        return {"query": q, "source": source, "count": len(items), "items": items}
    except Exception as exc:
        return {
            "query": q,
            "source": "desconocida",
            "count": 0,
            "items": [],
            "note": f"No se pudo consultar la fuente: {exc}",
        }


@router.get("/pet-catalog")
async def list_pet_catalog(
    user: CurrentUser,
    session: Annotated[AsyncSession, Depends(get_session)],
    limit: int = Query(default=200, ge=1, le=500),
) -> list[dict[str, Any]]:
    rows = await session.scalars(
        select(SupplierCatalogItem)
        .where(SupplierCatalogItem.user_id == user.id)
        .order_by(SupplierCatalogItem.imported_at.desc())
        .limit(limit)
    )
    return [_catalog_dict(item) for item in rows]


@router.post("/pet-catalog/import")
async def import_pet_catalog(
    body: PetCatalogImportIn,
    user: CurrentUser,
    session: Annotated[AsyncSession, Depends(get_session)],
) -> dict[str, Any]:
    saved: list[SupplierCatalogItem] = []
    for item in body.items:
        name = item.name.strip()
        supplier = item.supplier.strip() or "Dropi"
        source_url = item.source_url.strip()
        row = await session.scalar(
            select(SupplierCatalogItem)
            .where(
                SupplierCatalogItem.user_id == user.id,
                SupplierCatalogItem.supplier == supplier,
                SupplierCatalogItem.name == name,
                SupplierCatalogItem.source_url == source_url,
            )
            .limit(1)
        )
        if row is None:
            row = SupplierCatalogItem(
                user_id=user.id,
                name=name,
                supplier=supplier,
                source_url=source_url,
            )
            session.add(row)
        row.category = item.category
        row.imported_at = utc_now_naive()
        row.supplier_cost_clp = item.supplier_cost_clp
        row.supplier_shipping_clp = item.supplier_shipping_clp
        row.stock = item.stock
        row.dispatch_days = item.dispatch_days
        saved.append(row)
    await session.commit()
    return {"count": len(saved), "items": [_catalog_dict(item) for item in saved]}


@router.delete("/pet-catalog/{item_id}")
async def delete_pet_catalog_item(
    item_id: str,
    user: CurrentUser,
    session: Annotated[AsyncSession, Depends(get_session)],
) -> dict[str, bool]:
    item = await session.get(SupplierCatalogItem, item_id)
    if not item or item.user_id != user.id:
        raise HTTPException(
            status_code=404, detail="Producto de proveedor no encontrado."
        )
    await session.delete(item)
    await session.commit()
    return {"ok": True}


@router.post("/pet-compare")
async def compare_pet(
    body: PetCompareIn,
    user: CurrentUser,
) -> dict[str, Any]:
    try:
        return await compare_pet_product(body.model_dump(), limit=20)
    except httpx.HTTPError:
        raise HTTPException(
            status_code=502,
            detail="Mercado Libre no respondió. No se mostrarán resultados de demostración como si fueran reales.",
        )
    except ValueError as exc:
        raise HTTPException(status_code=422, detail=str(exc))
