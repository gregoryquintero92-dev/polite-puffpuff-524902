"""Tests del Creative Studio."""

import pytest
from httpx import ASGITransport, AsyncClient

from src.main import app
from src.services.creative import DISCLOSURE


@pytest.mark.asyncio
async def test_generate_includes_disclosure():
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as ac:
        reg = await ac.post(
            "/api/auth/register",
            json={"email": "test@example.com", "password": "TestPassword123!"},
        )
        token = reg.json()["access_token"]
        headers = {"Authorization": f"Bearer {token}"}
        r = await ac.post(
            "/api/creative/generate",
            headers=headers,
            json={"product": {"title": "Curso X"}, "platform": "tiktok"},
        )
        assert r.status_code == 200
        body = r.json()
        assert DISCLOSURE in body["content"] or body["disclosure"] == DISCLOSURE

        lst = await ac.get("/api/creative", headers=headers)
        assert lst.status_code == 200
        assert len(lst.json()) == 1