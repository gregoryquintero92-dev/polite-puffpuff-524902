"""Tests de analítica y comisiones."""

import pytest
from httpx import ASGITransport, AsyncClient

from src.db.session import SessionLocal
from src.main import app
from src.models.orm import Commission, Conversion


@pytest.mark.asyncio
async def test_analytics_separates_states():
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as ac:
        reg = await ac.post(
            "/api/auth/register",
            json={"email": "test@example.com", "password": "TestPassword123!"},
        )
        token = reg.json()["access_token"]
        user_id = (await ac.get("/api/auth/me", headers={"Authorization": f"Bearer {token}"})).json()["id"]

        async with SessionLocal() as session:
            conv = Conversion(
                user_id=user_id,
                link_id="link1",
                commission_est=10.0,
                commission_status="approved",
            )
            session.add(conv)
            await session.commit()
            session.add(Commission(user_id=user_id, conversion_id=conv.id, amount=10.0, status="approved"))
            session.add(Commission(user_id=user_id, conversion_id=conv.id, amount=5.0, status="pending"))
            await session.commit()

        r = await ac.get("/api/analytics/summary", headers={"Authorization": f"Bearer {token}"})
        assert r.status_code == 200
        body = r.json()
        assert body["commission_approved"] == 10.0
        assert body["commission_pending"] == 5.0
        assert body["commission_paid"] == 0.0
        assert body["commission_estimated"] == 10.0