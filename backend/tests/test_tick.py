"""Tests del programador (tick) y bandeja (inbox)."""

import pytest
from httpx import ASGITransport, AsyncClient

from src.main import app


@pytest.mark.asyncio
async def test_tick_runs_and_fills_inbox():
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as ac:
        reg = await ac.post(
            "/api/auth/register",
            json={"email": "test@example.com", "password": "TestPassword123!"},
        )
        token = reg.json()["access_token"]
        h = {"Authorization": f"Bearer {token}"}

        # Crea automatización habilitada con intervalo 0 (siempre toca).
        await ac.post(
            "/api/automation",
            headers=h,
            json={"name": "cada 60", "mode": "supervised", "rules": {"interval_minutes": 0}},
        )
        # Activa la automatización.
        autos = (await ac.get("/api/automation", headers=h)).json()["automations"]
        aid = autos[0]["id"]
        await ac.patch(f"/api/automation/{aid}", headers=h, json={"enabled": True})

        # Ejecuta tick.
        r = await ac.post("/api/automation/tick", headers=h)
        assert r.json()["ran"] == 1

        # La bandeja tiene el producto con enlace.
        inbox = await ac.get("/api/research/inbox", headers=h)
        assert inbox.status_code == 200
        items = inbox.json()
        assert len(items) == 1
        assert items[0]["affiliate_url"].startswith("https://test.afiliado.local/")