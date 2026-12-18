"""Conector real de Temu (vía Impact.com Partner API v15).

Temu no expone API pública de afiliados; su programa se gestiona en Impact.com.
Este conector verifica las credenciales de Impact (AccountSID + AuthToken) contra
un endpoint real. Solo marca conectada si Impact responde 200.

Auth: HTTP Basic (AccountSID como usuario, AuthToken como contraseña).
Docs: https://integrations.impact.com/partner-api-reference/partner-v15
"""

import httpx

BASE_URL = "https://api.impact.com"
HEADERS = {"Accept": "application/json", "User-Agent": "YAZ-Affiliate-AI/0.1"}


async def verify(account_sid: str, auth_token: str) -> bool:
    if not account_sid or not auth_token:
        return False
    try:
        async with httpx.AsyncClient(timeout=20.0, headers=HEADERS) as client:
            resp = await client.get(
                f"{BASE_URL}/Mediapartners/{account_sid}/MediaProperties",
                auth=(account_sid, auth_token),
            )
            return resp.status_code == 200
    except Exception:
        return False


async def fetch_campaigns(account_sid: str, auth_token: str) -> list[dict]:
    """Lista las campañas (programas) unidas a la cuenta de Impact."""
    if not account_sid or not auth_token:
        return []
    try:
        async with httpx.AsyncClient(timeout=20.0, headers=HEADERS) as client:
            resp = await client.get(
                f"{BASE_URL}/Mediapartners/{account_sid}/Campaigns",
                auth=(account_sid, auth_token),
            )
            if resp.status_code != 200:
                return []
            data = resp.json()
            if isinstance(data, dict):
                data = data.get("Campaigns", [])
            return data or []
    except Exception:
        return []


async def make_tracking_link(
    account_sid: str, auth_token: str, program_id: str, deep_link: str
) -> str | None:
    """Genera un link de afiliado real de Temu con deep-link."""
    if not account_sid or not auth_token or not program_id:
        return None
    params = {"DeepLink": deep_link} if deep_link else {}
    try:
        async with httpx.AsyncClient(timeout=20.0, headers=HEADERS) as client:
            resp = await client.post(
                f"{BASE_URL}/Mediapartners/{account_sid}/Programs/{program_id}/TrackingLinks",
                auth=(account_sid, auth_token),
                params=params,
            )
            if resp.status_code != 200:
                return None
            return resp.json().get("TrackingURL")
    except Exception:
        return None


__all__ = ["verify", "fetch_campaigns", "make_tracking_link"]