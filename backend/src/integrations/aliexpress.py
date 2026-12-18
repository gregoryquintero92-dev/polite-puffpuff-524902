"""Conector real de AliExpress Affiliate (TOP v2.0).

Verifica App Key + App Secret firmando una petición real
(`aliexpress.affiliate.hotproduct.query`). Solo marca conectada si la API
responde sin error.

Firma (MD5):
  1. Parámetros comunes + de negocio (sin `sign`).
  2. Ordenar claves alfabéticamente y concatenar key+value.
  3. s = secret + concatenado + secret
  4. sign = MD5(s) en hex MAYÚSCULAS.
POST form-urlencoded a https://api-sg.aliexpress.com/sync
"""

import hashlib
from datetime import datetime, timedelta, timezone
from typing import Any

import httpx

API_URL = "https://api-sg.aliexpress.com/sync"
GMT8 = timezone(timedelta(hours=8))


def _sign(params: dict[str, str], secret: str) -> str:
    items = sorted((k, v) for k, v in params.items() if k != "sign" and v != "")
    concat = "".join(f"{k}{v}" for k, v in items)
    raw = f"{secret}{concat}{secret}"
    return hashlib.md5(raw.encode("utf-8")).hexdigest().upper()


async def verify(app_key: str, app_secret: str, tracking_id: str = "") -> bool:
    if not app_key or not app_secret:
        return False
    params: dict[str, str] = {
        "method": "aliexpress.affiliate.hotproduct.query",
        "app_key": app_key,
        "sign_method": "md5",
        "timestamp": datetime.now(GMT8).strftime("%Y-%m-%d %H:%M:%S"),
        "format": "json",
        "v": "2.0",
        "keywords": "phone",
        "target_currency": "USD",
        "target_language": "EN",
    }
    if tracking_id:
        params["tracking_id"] = tracking_id
    params["sign"] = _sign(params, app_secret)
    headers = {
        "Content-Type": "application/x-www-form-urlencoded;charset=utf-8",
        "User-Agent": "YAZ-Affiliate-AI/0.1",
    }
    try:
        async with httpx.AsyncClient(timeout=20.0, headers=headers) as client:
            resp = await client.post(API_URL, data=params)
            if resp.status_code != 200:
                return False
            data: dict[str, Any] = resp.json()
            # La API devuelve 200 incluso con error; detectar error en el cuerpo.
            err = str(data.get("is_error", "")).upper() == "T"
            has_error = "error_response" in data or "error" in data
            return not (err or has_error)
    except Exception:
        return False


__all__ = ["verify"]