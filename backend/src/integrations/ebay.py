"""Conector real de eBay Partner Network (OAuth2 client credentials).

Verifica App ID (client_id) + Cert ID (client_secret) intercambiándolos por un
access_token. Solo marca conectada si eBay responde con token.

Docs: https://developer.ebay.com/develop/guides/sell/authorization
"""

import base64

import httpx

TOKEN_URL = "https://api.ebay.com/identity/v1/oauth2/token"
SCOPE = "https://api.ebay.com/oauth/api_scope"


async def verify(client_id: str, client_secret: str) -> bool:
    if not client_id or not client_secret:
        return False
    basic = base64.b64encode(f"{client_id}:{client_secret}".encode()).decode()
    headers = {
        "Content-Type": "application/x-www-form-urlencoded",
        "Authorization": f"Basic {basic}",
        "User-Agent": "YAZ-Affiliate-AI/0.1",
    }
    data = {"grant_type": "client_credentials", "scope": SCOPE}
    try:
        async with httpx.AsyncClient(timeout=20.0, headers=headers) as client:
            resp = await client.post(TOKEN_URL, data=data)
            if resp.status_code != 200:
                return False
            return bool(resp.json().get("access_token"))
    except Exception:
        return False


__all__ = ["verify"]