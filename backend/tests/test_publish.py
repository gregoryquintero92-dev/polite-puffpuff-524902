"""Tests del gestor de publicaciones."""

import pytest
from httpx import ASGITransport, AsyncClient

from src.main import app


@pytest.mark.asyncio
async def test_prepare_assisted_package():
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as ac:
        reg = await ac.post(
            "/api/auth/register",
            json={"email": "test@example.com", "password": "TestPassword123!"},
        )
        token = reg.json()["access_token"]
        headers = {"Authorization": f"Bearer {token}"}
        r = await ac.post(
            "/api/publish/prepare",
            headers=headers,
            json={
                "channel": "tiktok",
                "content": "Mira esto",
                "affiliate_url": "https://hotmart.net/abc",
            },
        )
        assert r.status_code == 200
        body = r.json()
        assert body["mode"] == "assisted"
        assert "https://hotmart.net/abc" in body["package"]

        posts = await ac.get("/api/publish", headers=headers)
        assert posts.status_code == 200
        assert posts.json()[0]["status"] == "prepared"

        pid = body["id"]
        mark = await ac.patch(
            f"/api/publish/{pid}", headers=headers, json={"status": "published"}
        )
        assert mark.status_code == 200
        assert mark.json()["status"] == "published"