"""Prueba integral: flujo completo real de FASE 1 a FASE 10."""

import pytest
from httpx import ASGITransport, AsyncClient

from src.main import app


@pytest.mark.asyncio
async def test_full_pipeline():
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as ac:
        # 1. Registro (owner).
        reg = await ac.post(
            "/api/auth/register",
            json={"email": "test@example.com", "password": "TestPassword123!"},
        )
        assert reg.status_code == 201
        token = reg.json()["access_token"]
        h = {"Authorization": f"Bearer {token}"}

        # 2. Conexión de cuenta cifrada.
        acc = await ac.post(
            "/api/accounts",
            headers=h,
            json={"platform": "hotmart", "credentials": {"api_key": "REPLACE_ME"}},
        )
        assert acc.json()["status"] == "connected"

        # 3. Investigación con datos de prueba.
        research = await ac.post(
            "/api/research/run",
            headers=h,
            json={
                "source": "test",
                "min_score": 50,
                "candidates": [
                    {
                        "platform": "test",
                        "title": "Curso RD",
                        "demand": 0.9,
                        "commission": 0.8,
                        "conversion": 0.7,
                        "competition": 0.6,
                        "quality": 0.8,
                        "risk": 0.9,
                    }
                ],
            },
        )
        assert research.json()["selected"] == 1

        # 4. Creative con divulgación.
        cre = await ac.post(
            "/api/creative/generate",
            headers=h,
            json={"product": {"title": "Curso RD"}, "platform": "tiktok"},
        )
        assert cre.status_code == 200

        # 5. Publicación asistida.
        pub = await ac.post(
            "/api/publish/prepare",
            headers=h,
            json={"channel": "tiktok", "content": "Ver", "affiliate_url": "https://x.y/z"},
        )
        assert pub.json()["mode"] == "assisted"

        # 6. Automatización: crear y procesar cola.
        await ac.post(
            "/api/automation",
            headers=h,
            json={"name": "flujo", "mode": "supervised", "rules": {}},
        )
        run = await ac.post("/api/automation/run-once", headers=h)
        assert run.json()["processed"] >= 0

        # 7. Analítica responde.
        an = await ac.get("/api/analytics/summary", headers=h)
        assert an.status_code == 200

        # 8. Dashboard con datos reales.
        dash = await ac.get("/api/dashboard/summary", headers=h)
        assert dash.json()["products_analyzed"] == 1


@pytest.mark.asyncio
async def test_user_isolation():
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as ac:
        r1 = await ac.post(
            "/api/auth/register", json={"email": "test@example.com", "password": "TestPassword123!"}
        )
        r2 = await ac.post(
            "/api/auth/register", json={"email": "second@example.com", "password": "TestPassword123!"}
        )
        h1 = {"Authorization": f"Bearer {r1.json()['access_token']}"}
        h2 = {"Authorization": f"Bearer {r2.json()['access_token']}"}

        await ac.post(
            "/api/research/run",
            headers=h1,
            json={"source": "test", "candidates": [{"title": "Solo A"}]},
        )
        # B no ve los productos de A.
        prods_b = await ac.get("/api/research/products", headers=h2)
        assert prods_b.json() == []


@pytest.mark.asyncio
async def test_duplicate_conversion_rejected():
    from src.db.session import SessionLocal
    from src.models.orm import Conversion

    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as ac:
        reg = await ac.post(
            "/api/auth/register", json={"email": "test@example.com", "password": "TestPassword123!"}
        )
        token = reg.json()["access_token"]
        uid = (await ac.get("/api/auth/me", headers={"Authorization": f"Bearer {token}"})).json()["id"]

        async with SessionLocal() as session:
            session.add(Conversion(user_id=uid, link_id="L1", external_ref="REF-1"))
            await session.commit()
            session.add(Conversion(user_id=uid, link_id="L1", external_ref="REF-1"))
            with pytest.raises(Exception):
                await session.commit()