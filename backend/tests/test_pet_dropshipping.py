"""Tests económicos y rutas del módulo local de dropshipping."""

import pytest
from httpx import ASGITransport, AsyncClient

from src.main import app
from src.services.pet_dropshipping import calculate_economics


@pytest.mark.parametrize(
    ("supplier_cost", "shipping", "advertising", "sale", "fee", "reserve", "profit"),
    [(5000, 800, 500, 10000, 10, 5, 2200)],
)
def test_margin_uses_only_entered_costs_and_fees(
    supplier_cost, shipping, advertising, sale, fee, reserve, profit
):
    result = calculate_economics(
        supplier_cost_clp=supplier_cost,
        supplier_shipping_clp=shipping,
        advertising_cost_clp=advertising,
        sale_price_clp=sale,
        marketplace_fee_pct=fee,
        return_reserve_pct=reserve,
    )
    assert result["total_cost_clp"] == 7800
    assert result["estimated_profit_clp"] == profit
    assert result["estimated_margin_pct"] == 22.0
    assert result["break_even_price_clp"] == 7412


def test_missing_supplier_shipping_does_not_claim_a_margin():
    result = calculate_economics(
        supplier_cost_clp=5000,
        supplier_shipping_clp=None,
        sale_price_clp=10000,
    )
    assert result["total_cost_clp"] is None
    assert result["estimated_profit_clp"] is None
    assert result["estimated_margin_pct"] is None
    assert result["break_even_price_clp"] is None


def test_missing_sale_price_does_not_invent_revenue():
    result = calculate_economics(
        supplier_cost_clp=5000,
        supplier_shipping_clp=800,
        sale_price_clp=None,
    )
    assert result["sale_price_clp"] is None
    assert result["estimated_profit_clp"] is None


async def _register(ac: AsyncClient, email: str) -> str:
    response = await ac.post(
        "/api/auth/register",
        json={"email": email, "password": "TestPassword123!"},
    )
    assert response.status_code == 201, response.text
    return response.json()["access_token"]


def _headers(token: str) -> dict[str, str]:
    return {"Authorization": f"Bearer {token}"}


def _catalog_item(**overrides):
    item = {
        "name": "Arenero plegable",
        "category": "gatos",
        "supplier": "Proveedor de prueba",
        "supplier_cost_clp": 6500,
        "supplier_shipping_clp": 1200,
        "stock": 10,
        "dispatch_days": 3,
        "source_url": "https://supplier.example/item/1",
    }
    item.update(overrides)
    return item


@pytest.mark.asyncio
async def test_catalog_import_updates_existing_item_and_delete_is_owner_scoped():
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as ac:
        owner_token = await _register(ac, "catalog-owner@example.com")
        other_token = await _register(ac, "catalog-other@example.com")

        imported = await ac.post(
            "/api/research/pet-catalog/import",
            headers=_headers(owner_token),
            json={"items": [_catalog_item()]},
        )
        assert imported.status_code == 200
        first_item = imported.json()["items"][0]
        assert imported.json()["count"] == 1

        updated = await ac.post(
            "/api/research/pet-catalog/import",
            headers=_headers(owner_token),
            json={"items": [_catalog_item(supplier_cost_clp=7000, stock=8)]},
        )
        assert updated.status_code == 200
        assert updated.json()["items"][0]["id"] == first_item["id"]
        assert updated.json()["items"][0]["supplier_cost_clp"] == 7000

        owner_list = await ac.get(
            "/api/research/pet-catalog", headers=_headers(owner_token)
        )
        other_list = await ac.get(
            "/api/research/pet-catalog", headers=_headers(other_token)
        )
        assert len(owner_list.json()) == 1
        assert other_list.json() == []

        forbidden_delete = await ac.delete(
            f"/api/research/pet-catalog/{first_item['id']}",
            headers=_headers(other_token),
        )
        assert forbidden_delete.status_code == 404
        deleted = await ac.delete(
            f"/api/research/pet-catalog/{first_item['id']}",
            headers=_headers(owner_token),
        )
        assert deleted.status_code == 200
        assert deleted.json() == {"ok": True}


@pytest.mark.asyncio
async def test_compare_uses_clp_median_and_keeps_unknowns(monkeypatch):
    async def fake_search(query: str, limit: int = 10):
        assert query == "arenero plegable gato"
        return [
            {
                "platform": "mercadolibre",
                "external_code": "MLC-1",
                "title": "Arenero plegable comparable",
                "url": "https://articulo.mercadolibre.cl/MLC-1",
                "price": 15000,
                "currency_id": "CLP",
                "sold_quantity": None,
                "available_quantity": 4,
                "condition": "new",
                "thumbnail": "",
            },
            {
                "platform": "mercadolibre",
                "external_code": "MLC-2",
                "title": "Otro artículo comparable",
                "url": "https://articulo.mercadolibre.cl/MLC-2",
                "price": 20,
                "currency_id": "USD",
                "sold_quantity": 9,
                "available_quantity": None,
                "condition": "new",
                "thumbnail": "",
            },
        ]

    monkeypatch.setattr(
        "src.services.pet_dropshipping.search_mercadolibre", fake_search
    )
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as ac:
        token = await _register(ac, "compare@example.com")
        response = await ac.post(
            "/api/research/pet-compare",
            headers=_headers(token),
            json={
                **_catalog_item(supplier_shipping_clp=None),
                "query": "arenero plegable gato",
                "sale_price_clp": None,
                "marketplace_fee_pct": 0,
                "return_reserve_pct": 0,
                "advertising_cost_clp": 0,
            },
        )

    assert response.status_code == 200, response.text
    data = response.json()
    assert data["market_source"] == "Mercado Libre Chile (MLC)"
    assert data["competitor_count"] == 2
    assert data["median_competitor_price_clp"] == 15000
    assert data["economics"]["price_basis"] == "mediana_competencia_mlc"
    assert data["economics"]["estimated_margin_pct"] is None
    assert data["economics"]["break_even_price_clp"] is None
    assert data["competitors"][0]["sold_quantity"] is None
    assert any("despacho" in item.lower() for item in data["missing_data"])
