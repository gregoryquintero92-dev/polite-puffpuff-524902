"""Tests de seguridad: cifrado de credenciales y roles."""

import pytest
from httpx import ASGITransport, AsyncClient

from src.core.crypto import decrypt, encrypt
from src.main import app


def test_crypto_roundtrip():
    secret = "token-oauth-super-secreto-123"
    enc = encrypt(secret)
    assert enc != secret
    assert decrypt(enc) == secret


def test_crypto_empty():
    assert encrypt("") == ""
    assert decrypt("") == ""


@pytest.mark.asyncio
async def test_first_user_is_owner():
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as ac:
        reg = await ac.post(
            "/api/auth/register",
            json={"email": "test@example.com", "password": "TestPassword123!"},
        )
        assert reg.status_code == 201
        token = reg.json()["access_token"]
        me = await ac.get("/api/auth/me", headers={"Authorization": f"Bearer {token}"})
        assert me.json()["role"] == "owner"


@pytest.mark.asyncio
async def test_second_user_is_member():
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as ac:
        await ac.post(
            "/api/auth/register",
            json={"email": "test@example.com", "password": "TestPassword123!"},
        )
        reg2 = await ac.post(
            "/api/auth/register",
            json={"email": "second@example.com", "password": "TestPassword123!"},
        )
        token = reg2.json()["access_token"]
        me = await ac.get("/api/auth/me", headers={"Authorization": f"Bearer {token}"})
        assert me.json()["role"] == "member"