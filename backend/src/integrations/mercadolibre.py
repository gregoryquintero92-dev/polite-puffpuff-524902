"""Conectores de búsqueda para Mercado Libre Chile y catálogo de demostración.

El buscador MLC es de solo lectura. DummyJSON existe únicamente para la función
antigua de demostración y nunca debe presentarse como dato de mercado chileno.
"""

from typing import Any

import httpx

HEADERS = {"User-Agent": "YAZ-Affiliate-AI/0.2", "Accept": "application/json"}
MLC_SEARCH_URL = "https://api.mercadolibre.com/sites/MLC/search"


async def search_mercadolibre(query: str, limit: int = 10) -> list[dict[str, Any]]:
    """Busca publicaciones públicas de Mercado Libre Chile (sitio MLC)."""
    clean_query = query.strip()
    if not clean_query:
        return []
    params = {"q": clean_query[:120], "limit": max(1, min(limit, 50))}
    async with httpx.AsyncClient(timeout=20.0, headers=HEADERS) as client:
        resp = await client.get(MLC_SEARCH_URL, params=params)
        if resp.status_code in (401, 403):
            return []
        resp.raise_for_status()
        data = resp.json()

    out: list[dict[str, Any]] = []
    for item in data.get("results", []):
        price = item.get("price")
        try:
            clean_price = float(price) if price is not None else None
        except (TypeError, ValueError):
            clean_price = None
        sold = item.get("sold_quantity")
        available = item.get("available_quantity")
        out.append(
            {
                "platform": "mercadolibre",
                "external_code": str(item.get("id", "")),
                "title": str(item.get("title", "")),
                "url": str(item.get("permalink", "")),
                "price": clean_price,
                "currency_id": str(item.get("currency_id", "")),
                "sold_quantity": int(sold) if sold is not None else None,
                "available_quantity": int(available) if available is not None else None,
                "condition": str(item.get("condition", "")),
                "thumbnail": str(item.get("thumbnail", "")),
            }
        )
    return out


async def search_dummyjson(query: str, limit: int = 10) -> list[dict[str, Any]]:
    """Catálogo de muestra para probar la interfaz; no es dato de Chile."""
    url = "https://dummyjson.com/products/search"
    params = {"q": query.strip()[:120], "limit": max(1, min(limit, 30))}
    async with httpx.AsyncClient(timeout=15.0, headers=HEADERS) as client:
        resp = await client.get(url, params=params)
        resp.raise_for_status()
        data = resp.json()
    out: list[dict[str, Any]] = []
    for item in data.get("products", []):
        pid = item.get("id")
        out.append(
            {
                "platform": "dummyjson_demo",
                "external_code": str(pid),
                "title": str(item.get("title", "")),
                "url": f"https://dummyjson.com/products/{pid}",
                "price": float(item.get("price", 0) or 0),
                "currency_id": "USD",
                # DummyJSON stock is not sales, so do not put it in sold_quantity.
                "sold_quantity": None,
                "available_quantity": item.get("stock"),
                "condition": "demo",
                "thumbnail": str(item.get("thumbnail", "")),
            }
        )
    return out


async def verify_token(access_token: str) -> bool:
    """Verifica un token de Mercado Libre consultando el perfil autorizado."""
    if not access_token:
        return False
    headers = {**HEADERS, "Authorization": f"Bearer {access_token}"}
    try:
        async with httpx.AsyncClient(timeout=15.0, headers=headers) as client:
            resp = await client.get("https://api.mercadolibre.com/users/me")
            return resp.status_code == 200
    except httpx.HTTPError:
        return False


async def search_products(query: str, limit: int = 10) -> tuple[list[dict[str, Any]], str]:
    """Búsqueda heredada: MLC primero y catálogo de muestra explícito si falla."""
    ml = await search_mercadolibre(query, limit)
    if ml:
        return ml, "mercadolibre_mlc"
    demo = await search_dummyjson(query, limit)
    return demo, "dummyjson_demo"


__all__ = ["search_products", "search_mercadolibre", "search_dummyjson", "verify_token"]
