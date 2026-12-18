"""Verificación de acceso OAuth2 de Hotmart.

Este módulo solo obtiene un token para comprobar las credenciales; no busca
productos ni genera links de afiliado en esta versión. El formato del POST
sigue el ejemplo de autenticación publicado por Hotmart. No registres la URL
completa de esta llamada en logs porque Hotmart documenta credenciales en query.
"""

import base64
from typing import Any

import httpx

TOKEN_URL = "https://api-sec-vlc.hotmart.com/security/oauth/token"


async def get_token(client_id: str, client_secret: str) -> str | None:
    if not client_id or not client_secret:
        return None
    basic = base64.b64encode(f"{client_id}:{client_secret}".encode()).decode()
    headers = {
        "Content-Type": "application/json",
        "Accept": "application/json",
        "Authorization": f"Basic {basic}",
        "User-Agent": "YAZ-Affiliate-AI/0.2",
    }
    params = {
        "grant_type": "client_credentials",
        "client_id": client_id,
        "client_secret": client_secret,
    }
    try:
        async with httpx.AsyncClient(timeout=20.0, headers=headers) as client:
            resp = await client.post(TOKEN_URL, params=params)
            if resp.status_code != 200:
                return None
            data: dict[str, Any] = resp.json()
            token = data.get("access_token")
            return str(token) if token else None
    except (httpx.HTTPError, ValueError):
        return None


async def verify(client_id: str, client_secret: str) -> bool:
    return await get_token(client_id, client_secret) is not None


__all__ = ["get_token", "verify"]
