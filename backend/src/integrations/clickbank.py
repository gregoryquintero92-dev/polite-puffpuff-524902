"""Conector real de ClickBank (REST 1.3).

Verifica el par de claves (developer key + clerk/api key) contra el endpoint
público `quickstats/count`. Solo marca conectada si ClickBank responde 200.

Autenticación: header `Authorization: <DEV-KEY>:<API-KEY>` (sin "Bearer").
Docs: https://api.clickbank.com/rest/1.3
"""

from datetime import date, timedelta

import httpx

BASE_URL = "https://api.clickbank.com/rest/1.3"
HEADERS = {"Accept": "application/json", "User-Agent": "YAZ-Affiliate-AI/0.1"}


async def verify(dev_key: str, api_key: str, nickname: str) -> bool:
    if not dev_key or not api_key or not nickname:
        return False
    today = date.today()
    params = {
        "account": nickname,
        "startDate": (today - timedelta(days=7)).isoformat(),
        "endDate": today.isoformat(),
    }
    headers = {**HEADERS, "Authorization": f"{dev_key}:{api_key}"}
    try:
        async with httpx.AsyncClient(timeout=20.0, headers=headers) as client:
            resp = await client.get(f"{BASE_URL}/quickstats/count", params=params)
            return resp.status_code == 200
    except Exception:
        return False


__all__ = ["verify"]