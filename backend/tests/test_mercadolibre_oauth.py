"""Pruebas locales del inicio OAuth de Mercado Libre.

No se falsifican los endpoints externos. El intercambio real requiere las
credenciales y la aplicación de Mercado Libre del usuario.
"""

from __future__ import annotations

import hashlib
from urllib.parse import parse_qs, urlsplit

import pytest
from httpx import ASGITransport, AsyncClient
from sqlalchemy import select

from src.core.config import get_settings
from src.db.session import SessionLocal
from src.main import app
from src.models.orm import OAuthState, User


async def _register(ac: AsyncClient) -> str:
    response = await ac.post(
        "/api/auth/register",
        json={"email": "oauth@example.com", "password": "TestPassword123!"},
    )
    assert response.status_code == 201
    return response.json()["access_token"]


@pytest.mark.asyncio
async def test_authorize_requires_backend_configuration(monkeypatch):
    settings = get_settings()
    monkeypatch.setattr(settings, "mercadolibre_app_id", "")
    monkeypatch.setattr(settings, "mercadolibre_client_secret", "")
    monkeypatch.setattr(settings, "mercadolibre_redirect_uri", "")

    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as ac:
        token = await _register(ac)
        response = await ac.get(
            "/api/oauth/mercadolibre/authorize",
            headers={"Authorization": f"Bearer {token}"},
        )

    assert response.status_code == 503
    assert "no está configurado" in response.json()["detail"]


@pytest.mark.asyncio
async def test_status_reports_only_if_backend_configured(monkeypatch):
    settings = get_settings()
    monkeypatch.setattr(settings, "mercadolibre_app_id", "")
    monkeypatch.setattr(settings, "mercadolibre_client_secret", "")
    monkeypatch.setattr(settings, "mercadolibre_redirect_uri", "")

    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as ac:
        token = await _register(ac)
        headers = {"Authorization": f"Bearer {token}"}
        unavailable = await ac.get("/api/oauth/mercadolibre/status", headers=headers)
        assert unavailable.status_code == 200
        assert unavailable.json() == {"configured": False}

        monkeypatch.setattr(settings, "mercadolibre_app_id", "app-test-ml")
        monkeypatch.setattr(
            settings, "mercadolibre_client_secret", "private-test-secret"
        )
        monkeypatch.setattr(
            settings,
            "mercadolibre_redirect_uri",
            "https://api.yaz.example/api/oauth/mercadolibre/callback",
        )
        available = await ac.get("/api/oauth/mercadolibre/status", headers=headers)
        assert available.status_code == 200
        assert available.json() == {"configured": True}
        assert "private-test-secret" not in available.text


@pytest.mark.asyncio
async def test_authorize_uses_fixed_https_uri_and_persists_only_state_hash(monkeypatch):
    settings = get_settings()
    monkeypatch.setattr(settings, "mercadolibre_app_id", "app-test-ml")
    monkeypatch.setattr(settings, "mercadolibre_client_secret", "secret-not-returned")
    monkeypatch.setattr(
        settings,
        "mercadolibre_redirect_uri",
        "https://api.yaz.example/api/oauth/mercadolibre/callback",
    )

    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as ac:
        token = await _register(ac)
        response = await ac.get(
            "/api/oauth/mercadolibre/authorize",
            headers={"Authorization": f"Bearer {token}"},
        )

    assert response.status_code == 200
    authorization_url = response.json()["authorization_url"]
    parts = urlsplit(authorization_url)
    params = parse_qs(parts.query)
    assert parts.scheme == "https"
    assert parts.netloc == "auth.mercadolibre.cl"
    assert parts.path == "/authorization"
    assert params["client_id"] == ["app-test-ml"]
    assert params["redirect_uri"] == [
        "https://api.yaz.example/api/oauth/mercadolibre/callback"
    ]
    assert params["response_type"] == ["code"]
    assert params["scope"] == ["offline_access"]
    assert len(params["state"][0]) >= 40
    assert "secret-not-returned" not in authorization_url

    async with SessionLocal() as session:
        row = await session.scalar(
            select(OAuthState).where(OAuthState.provider == "mercadolibre")
        )
    assert row is not None
    assert row.state_hash == hashlib.sha256(params["state"][0].encode()).hexdigest()
    assert row.state_hash != params["state"][0]
    assert row.consumed_at is None


@pytest.mark.asyncio
async def test_authorize_rejects_non_https_or_variable_redirect(monkeypatch):
    settings = get_settings()
    monkeypatch.setattr(settings, "mercadolibre_app_id", "app-test-ml")
    monkeypatch.setattr(settings, "mercadolibre_client_secret", "secret-not-returned")
    monkeypatch.setattr(
        settings, "mercadolibre_redirect_uri", "http://localhost/callback"
    )

    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as ac:
        token = await _register(ac)
        response = await ac.get(
            "/api/oauth/mercadolibre/authorize",
            headers={"Authorization": f"Bearer {token}"},
        )

    assert response.status_code == 503
    assert "HTTPS fija" in response.json()["detail"]


@pytest.mark.asyncio
async def test_callback_rejects_unknown_or_replayed_state_without_network():
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as ac:
        invalid = await ac.get(
            "/api/oauth/mercadolibre/callback",
            params={"code": "one-time-code", "state": "not-issued-by-yaz"},
        )
        assert invalid.status_code == 400
        assert "vencido o ya utilizado" in invalid.json()["detail"]

        await _register(ac)
        row_state = "replay-test-state-value"
        async with SessionLocal() as session:
            owner = await session.scalar(
                select(User).where(User.email == "oauth@example.com")
            )
            assert owner is not None
            session.add(
                OAuthState(
                    provider="mercadolibre",
                    user_id=owner.id,
                    state_hash=hashlib.sha256(row_state.encode()).hexdigest(),
                    expires_at=9_999_999_999,
                )
            )
            await session.commit()

        canceled = await ac.get(
            "/api/oauth/mercadolibre/callback",
            params={"state": row_state, "error": "access_denied"},
        )
        replay = await ac.get(
            "/api/oauth/mercadolibre/callback",
            params={"state": row_state, "error": "access_denied"},
        )

    assert canceled.status_code == 400
    assert "no fue conectada" in canceled.text
    assert replay.status_code == 400
    assert "vencido o ya utilizado" in replay.json()["detail"]
