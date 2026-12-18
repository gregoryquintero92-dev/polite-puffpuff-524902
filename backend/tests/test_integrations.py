"""Tests de integraciones (capacidades y estado no conectado)."""

import pytest
from httpx import ASGITransport, AsyncClient

from src.integrations import list_capabilities
from src.main import app


def test_capabilities_declares_real_status():
    caps = {c["key"]: c for c in list_capabilities()}
    assert "hotmart" in caps
    assert caps["hotmart"]["status"] == "not_connected"
    assert caps["hotmart"]["approval_required"] is True


@pytest.mark.asyncio
async def test_status_endpoint_not_connected():
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as ac:
        reg = await ac.post(
            "/api/auth/register",
            json={"email": "test@example.com", "password": "TestPassword123!"},
        )
        token = reg.json()["access_token"]
        r = await ac.get(
            "/api/integrations/hotmart/status",
            headers={"Authorization": f"Bearer {token}"},
        )
        assert r.status_code == 200
        body = r.json()
        assert body["status"] == "not_connected"
        assert body["verified"] is False


@pytest.mark.asyncio
async def test_capabilities_endpoint():
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as ac:
        r = await ac.get("/api/integrations/capabilities")
        assert r.status_code == 200
        assert len(r.json()["platforms"]) >= 2