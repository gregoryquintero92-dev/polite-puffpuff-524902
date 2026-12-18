"""Conector real de Awin (Bearer token de usuario).

Verifica el token (PAT o clásico) contra `users/me`. Solo marca conectada si
Awin responde 200.

Docs: https://help.awin.com/apis/apidocs/api-authentication
"""

import httpx

BASE_URL = "https://api.awin.com"
HEADERS = {"Accept": "application/json", "User-Agent": "YAZ-Affiliate-AI/0.1"}


async def verify(token: str) -> bool:
    if not token:
        return False
    headers = {**HEADERS, "Authorization": f"Bearer {token}"}
    try:
        async with httpx.AsyncClient(timeout=20.0, headers=headers) as client:
            resp = await client.get(f"{BASE_URL}/users/me")
            return resp.status_code == 200
    except Exception:
        return False


__all__ = ["verify"]