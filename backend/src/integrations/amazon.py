"""Conector real de Amazon Product Advertising API v5 (AWS SigV4).

Verifica Access Key + Secret Key + Associate Tag consultando un ASIN conocido.
Solo marca conectada si Amazon responde 200 con datos.

Docs: https://webservices.amazon.com/pa/api/v5/documentation/
"""

import hashlib
import hmac
import uuid
from datetime import datetime, timezone
from typing import Any

import httpx

HOST = "webservices.amazon.com"
ENDPOINT = f"https://{HOST}/pa/api5/getitems"
SERVICE = "ProductAdvertisingAPI"
REGION = "us-east-1"
TARGET = "com.amazon.paapi5.v1.ProductAdvertisingAPIv1.GetItems"
MARKETPLACE = "www.amazon.com"


def _sha256(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def _hmac(key: bytes, msg: str) -> bytes:
    return hmac.new(key, msg.encode("utf-8"), hashlib.sha256).digest()


def _signing_key(secret: str, date: str) -> bytes:
    k = _hmac(("AWS4" + secret).encode("utf-8"), date)
    k = _hmac(k, REGION)
    k = _hmac(k, SERVICE)
    return _hmac(k, "aws4_request")


def _authorization(
    method: str, body: bytes, amz_date: str, day: str, access_key: str, secret: str
) -> str:
    payload_hash = _sha256(body)
    canonical_headers = (
        f"content-type:application/json; charset=utf-8\n"
        f"host:{HOST}\n"
        f"x-amz-date:{amz_date}\n"
        f"x-amz-target:{TARGET}\n"
    )
    signed_headers = "content-type;host;x-amz-date;x-amz-target"
    canonical_request = "\n".join(
        [method, "/pa/api5/getitems", "", canonical_headers, signed_headers, payload_hash]
    )
    scope = f"{day}/{REGION}/{SERVICE}/aws4_request"
    string_to_sign = "\n".join(
        ["AWS4-HMAC-SHA256", amz_date, scope, _sha256(canonical_request.encode())]
    )
    signing = _signing_key(secret, day)
    signature = hmac.new(
        signing, string_to_sign.encode("utf-8"), hashlib.sha256
    ).hexdigest()
    return (
        f"AWS4-HMAC-SHA256 Credential={access_key}/{scope}, "
        f"SignedHeaders={signed_headers}, Signature={signature}"
    )


async def verify(access_key: str, secret_key: str, associate_tag: str) -> bool:
    if not access_key or not secret_key or not associate_tag:
        return False
    body = {
        "ItemIds": ["B08N5WRWNW"],
        "Resources": ["ItemInfo.Title"],
        "PartnerTag": associate_tag,
        "PartnerType": "Associates",
        "Marketplace": MARKETPLACE,
    }
    import json

    payload: bytes = json.dumps(body).encode("utf-8")
    now = datetime.now(timezone.utc)
    amz_date = now.strftime("%Y%m%dT%H%M%SZ")
    day = now.strftime("%Y%m%d")
    headers = {
        "Content-Type": "application/json; charset=utf-8",
        "X-Amz-Target": TARGET,
        "X-Amz-Date": amz_date,
        "Authorization": _authorization(
            "POST", payload, amz_date, day, access_key, secret_key
        ),
        "amz-sdk-invocation-id": str(uuid.uuid4()),
        "amz-sdk-request": "attempt=1; max=1",
        "User-Agent": "YAZ-Affiliate-AI/0.1",
    }
    try:
        async with httpx.AsyncClient(timeout=20.0) as client:
            resp = await client.post(ENDPOINT, content=payload, headers=headers)
            if resp.status_code != 200:
                return False
            data: dict[str, Any] = resp.json()
            return "ItemsResult" in data
    except Exception:
        return False


__all__ = ["verify"]