"""Tests de cuentas conectadas (cifrado real)."""

import pytest
from httpx import ASGITransport, AsyncClient

from src.db.session import SessionLocal
from src.main import app
from src.models.orm import Account


@pytest.mark.asyncio
async def test_account_credentials_encrypted():
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as ac:
        reg = await ac.post(
            "/api/auth/register",
            json={"email": "test@example.com", "password": "TestPassword123!"},
        )
        token = reg.json()["access_token"]
        headers = {"Authorization": f"Bearer {token}"}
        created = await ac.post(
            "/api/accounts",
            headers=headers,
            json={
                "platform": "hotmart",
                "external_id": "ext-1",
                "credentials": {"api_key": "REPLACE_ME"},
            },
        )
        assert created.status_code == 200
        assert created.json()["status"] == "connected"

        async with SessionLocal() as session:
            acc = await session.get(Account, created.json()["id"])
            assert acc is not None
            assert "secret-xyz" not in acc.credentials_enc

        listed = await ac.get("/api/accounts", headers=headers)
        assert listed.status_code == 200
        assert listed.json()[0]["platform"] == "hotmart"