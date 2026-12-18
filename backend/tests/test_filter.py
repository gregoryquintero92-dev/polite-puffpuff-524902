"""Tests del filtro personalizado."""

import pytest
from httpx import ASGITransport, AsyncClient

from src.main import app
from src.services.filter import DEFAULT_RULES, passes


def test_passes_rejects_irrational_price():
    rules = dict(DEFAULT_RULES)
    item = {"price": 2_000_000, "sold_quantity": 100, "score": 80}
    ok, reason = passes(item, rules, True)
    assert ok is False
    assert "precio" in reason


def test_passes_rejects_low_trend():
    rules = dict(DEFAULT_RULES)
    item = {"price": 50_000, "sold_quantity": 5, "score": 80}
    ok, reason = passes(item, rules, True)
    assert ok is False
    assert "tendencia" in reason


def test_passes_accepts_reasonable():
    rules = dict(DEFAULT_RULES)
    item = {"price": 50_000, "sold_quantity": 200, "score": 80}
    ok, reason = passes(item, rules, True)
    assert ok is True


@pytest.mark.asyncio
async def test_filter_get_and_update():
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as ac:
        reg = await ac.post(
            "/api/auth/register",
            json={"email": "test@example.com", "password": "TestPassword123!"},
        )
        token = reg.json()["access_token"]
        h = {"Authorization": f"Bearer {token}"}

        r = await ac.get("/api/filter", headers=h)
        assert r.json()["max_price"] == DEFAULT_RULES["max_price"]

        up = await ac.put(
            "/api/filter", headers=h, json={"max_price": 100000, "min_sold": 50}
        )
        assert up.json()["max_price"] == 100000
        assert up.json()["min_sold"] == 50