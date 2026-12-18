"""Tests de agentes."""

import pytest
from httpx import ASGITransport, AsyncClient

from src.agents import list_agents
from src.main import app


def test_ten_agents():
    assert len(list_agents()) == 10


@pytest.mark.asyncio
async def test_run_deterministic_agent_traces():
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as ac:
        reg = await ac.post(
            "/api/auth/register",
            json={"email": "test@example.com", "password": "TestPassword123!"},
        )
        token = reg.json()["access_token"]
        headers = {"Authorization": f"Bearer {token}"}
        r = await ac.post(
            "/api/agents/product_intelligence/run",
            headers=headers,
            json={"product": "x"},
        )
        assert r.status_code == 200
        body = r.json()
        assert body["agent"] == "product_intelligence"
        assert body["traced"] is True


@pytest.mark.asyncio
async def test_unknown_agent_404():
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as ac:
        reg = await ac.post(
            "/api/auth/register",
            json={"email": "test@example.com", "password": "TestPassword123!"},
        )
        token = reg.json()["access_token"]
        r = await ac.post(
            "/api/agents/nope/run",
            headers={"Authorization": f"Bearer {token}"},
            json={},
        )
        assert r.status_code == 404