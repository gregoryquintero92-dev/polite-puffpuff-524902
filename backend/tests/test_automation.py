"""Tests de automatización (kill switch + cola idempotente)."""

import pytest
from httpx import ASGITransport, AsyncClient

from src.automation import is_killed, set_kill_switch
from src.main import app


@pytest.fixture(autouse=True)
def _reset_kill():
    set_kill_switch(False)
    yield
    set_kill_switch(False)


@pytest.mark.asyncio
async def test_kill_switch_blocks_queue():
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as ac:
        reg = await ac.post(
            "/api/auth/register",
            json={"email": "test@example.com", "password": "TestPassword123!"},
        )
        token = reg.json()["access_token"]
        headers = {"Authorization": f"Bearer {token}"}

        # El primer usuario es owner: puede activar el kill switch.
        ks = await ac.post("/api/automation/kill-switch?active=true", headers=headers)
        assert ks.status_code == 200
        assert is_killed() is True

        run = await ac.post("/api/automation/run-once", headers=headers)
        assert run.json()["processed"] == 0
        assert run.json()["reason"] == "kill_switch_active"


@pytest.mark.asyncio
async def test_run_once_processes_queue():
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as ac:
        reg = await ac.post(
            "/api/auth/register",
            json={"email": "test@example.com", "password": "TestPassword123!"},
        )
        token = reg.json()["access_token"]
        headers = {"Authorization": f"Bearer {token}"}
        # Genera una tarea encolada ejecutando un agente determinista.
        await ac.post("/api/agents/product_intelligence/run", headers=headers, json={})
        run = await ac.post("/api/automation/run-once", headers=headers)
        assert run.json()["processed"] >= 1


@pytest.mark.asyncio
async def test_create_automation():
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as ac:
        reg = await ac.post(
            "/api/auth/register",
            json={"email": "test@example.com", "password": "TestPassword123!"},
        )
        token = reg.json()["access_token"]
        headers = {"Authorization": f"Bearer {token}"}
        r = await ac.post(
            "/api/automation",
            headers=headers,
            json={"name": "Mi flujo", "mode": "supervised", "rules": {"min_score": 60}},
        )
        assert r.status_code == 200
        assert r.json()["mode"] == "supervised"
        assert r.json()["enabled"] is False