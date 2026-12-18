"""Tests del motor de investigación (scoring determinista)."""

import pytest
from httpx import ASGITransport, AsyncClient

from src.main import app
from src.services.scoring import classify_trend, score_product, ScoreInput


def test_score_bounds():
    r = score_product(ScoreInput(1, 1, 1, 1, 1, 1))
    assert r["score"] == 100.0
    r0 = score_product(ScoreInput(0, 0, 0, 0, 0, 0))
    assert r0["score"] == 0.0


def test_classify_trend():
    assert classify_trend(0.1, 0.1) == "emerging"
    assert classify_trend(0.6, 0.7) == "consolidated"
    assert classify_trend(0.05, 0.7) == "saturated"


@pytest.mark.asyncio
async def test_research_run_persists():
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as ac:
        reg = await ac.post(
            "/api/auth/register",
            json={"email": "test@example.com", "password": "TestPassword123!"},
        )
        token = reg.json()["access_token"]
        headers = {"Authorization": f"Bearer {token}"}
        payload = {
            "source": "test",
            "min_score": 50,
            "candidates": [
                {
                    "platform": "test",
                    "title": "Producto A",
                    "demand": 0.9,
                    "commission": 0.8,
                    "conversion": 0.7,
                    "competition": 0.6,
                    "quality": 0.8,
                    "risk": 0.9,
                },
                {
                    "platform": "test",
                    "title": "Producto B",
                    "demand": 0.1,
                    "commission": 0.1,
                    "conversion": 0.1,
                    "competition": 0.1,
                    "quality": 0.1,
                    "risk": 0.1,
                },
            ],
        }
        r = await ac.post("/api/research/run", headers=headers, json=payload)
        assert r.status_code == 200
        body = r.json()
        assert body["selected"] == 1
        assert body["discarded"] == 1
        assert body["source"] == "test"

        prods = await ac.get("/api/research/products", headers=headers)
        assert prods.status_code == 200
        assert prods.json()[0]["status"] == "selected"