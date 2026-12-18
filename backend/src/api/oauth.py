"""OAuth seguro para conectores que operan en nombre del vendedor.

La integración de Mercado Libre usa Authorization Code en el servidor.
Los tokens se cifran con la clave de YAZ y nunca se devuelven al navegador.
"""

from __future__ import annotations

import hashlib
import json
import secrets
import time
from typing import Annotated
from urllib.parse import urlencode, urlsplit

import httpx
from fastapi import APIRouter, Depends, HTTPException, Query, Response
from fastapi.responses import HTMLResponse
from sqlalchemy import delete, select, update
from sqlalchemy.ext.asyncio import AsyncSession

from ..core.config import get_settings
from ..core.crypto import decrypt, encrypt
from ..db.session import get_session
from ..models.orm import Account, OAuthState
from .auth import CurrentUser

router = APIRouter(prefix="/oauth", tags=["oauth"])

ML_AUTHORIZATION_URL = "https://auth.mercadolibre.cl/authorization"
ML_TOKEN_URL = "https://api.mercadolibre.com/oauth/token"
ML_PROFILE_URL = "https://api.mercadolibre.com/users/me"
STATE_TTL_SECONDS = 600
SessionDep = Annotated[AsyncSession, Depends(get_session)]


def _ml_config() -> tuple[str, str, str]:
    settings = get_settings()
    client_id = settings.mercadolibre_app_id.strip()
    client_secret = settings.mercadolibre_client_secret.strip()
    redirect_uri = settings.mercadolibre_redirect_uri.strip()
    if not client_id or not client_secret or not redirect_uri:
        raise HTTPException(
            status_code=503,
            detail=(
                "OAuth de Mercado Libre aún no está configurado en el backend. "
                "Faltan variables de entorno de la aplicación y el Redirect URI HTTPS."
            ),
        )
    parsed = urlsplit(redirect_uri)
    if (
        parsed.scheme != "https"
        or not parsed.netloc
        or parsed.username
        or parsed.password
        or parsed.query
        or parsed.fragment
    ):
        raise HTTPException(
            status_code=503,
            detail="El Redirect URI de Mercado Libre debe ser una URL HTTPS fija.",
        )
    return client_id, client_secret, redirect_uri


def _state_digest(value: str) -> str:
    return hashlib.sha256(value.encode("utf-8")).hexdigest()


def _callback_page(message: str, *, success: bool) -> HTMLResponse:
    color = "#166534" if success else "#991b1b"
    safe_message = (
        "Autorización completada. Ya puedes volver a YAZ."
        if success
        else "No se pudo completar la autorización. Vuelve a YAZ e inténtalo otra vez."
    )
    return HTMLResponse(
        content=(
            '<!doctype html><html lang="es"><meta charset="utf-8">'
            '<meta name="viewport" content="width=device-width,initial-scale=1">'
            f'<title>Conexión de Mercado Libre</title><body style="font:16px system-ui;'
            f'max-width:42rem;margin:4rem auto;padding:0 1rem;color:{color}">'
            f"<h1>{safe_message}</h1><p>{message}</p>"
            "<script>history.replaceState(null,'',location.pathname)</script>"
            "</body></html>"
        ),
        status_code=200 if success else 400,
        headers={
            "Cache-Control": "no-store",
            "Referrer-Policy": "no-referrer",
            "X-Content-Type-Options": "nosniff",
        },
    )


@router.get("/mercadolibre/status")
async def mercadolibre_oauth_status(user: CurrentUser) -> dict[str, bool]:
    """Indica si el backend está preparado sin exponer credenciales."""
    del user  # La configuración OAuth solo se muestra a usuarios autenticados.
    try:
        _ml_config()
    except HTTPException:
        return {"configured": False}
    return {"configured": True}


async def _consume_state(
    session: AsyncSession, raw_state: str, *, provider: str = "mercadolibre"
) -> OAuthState | None:
    now = int(time.time())
    digest = _state_digest(raw_state)
    result = await session.execute(
        update(OAuthState)
        .where(
            OAuthState.provider == provider,
            OAuthState.state_hash == digest,
            OAuthState.expires_at > now,
            OAuthState.consumed_at.is_(None),
        )
        .values(consumed_at=now)
    )
    if result.rowcount != 1:
        await session.rollback()
        return None
    await session.commit()
    return await session.scalar(
        select(OAuthState).where(
            OAuthState.provider == provider, OAuthState.state_hash == digest
        )
    )


@router.get("/mercadolibre/authorize")
async def authorize_mercadolibre(
    user: CurrentUser,
    session: SessionDep,
) -> dict[str, str]:
    client_id, _client_secret, redirect_uri = _ml_config()
    raw_state = secrets.token_urlsafe(32)
    now = int(time.time())
    await session.execute(
        delete(OAuthState).where(
            OAuthState.provider == "mercadolibre", OAuthState.expires_at <= now
        )
    )
    session.add(
        OAuthState(
            provider="mercadolibre",
            user_id=user.id,
            state_hash=_state_digest(raw_state),
            expires_at=now + STATE_TTL_SECONDS,
        )
    )
    await session.commit()

    query = urlencode(
        {
            "response_type": "code",
            "client_id": client_id,
            "redirect_uri": redirect_uri,
            "scope": "offline_access",
            "state": raw_state,
        }
    )
    return {"authorization_url": f"{ML_AUTHORIZATION_URL}?{query}"}


@router.get("/mercadolibre/callback", response_class=HTMLResponse)
async def mercadolibre_callback(
    session: SessionDep,
    code: str | None = Query(default=None, max_length=4096),
    state: str | None = Query(default=None, max_length=256),
    error: str | None = Query(default=None, max_length=128),
) -> Response:
    if not state:
        raise HTTPException(status_code=400, detail="Estado OAuth ausente o inválido.")
    oauth_state = await _consume_state(session, state)
    if oauth_state is None:
        raise HTTPException(
            status_code=400, detail="Estado OAuth vencido o ya utilizado."
        )
    if error or not code:
        return _callback_page("La cuenta no fue conectada.", success=False)

    client_id, client_secret, redirect_uri = _ml_config()
    try:
        async with httpx.AsyncClient(timeout=20.0, follow_redirects=False) as client:
            token_response = await client.post(
                ML_TOKEN_URL,
                data={
                    "grant_type": "authorization_code",
                    "client_id": client_id,
                    "client_secret": client_secret,
                    "code": code,
                    "redirect_uri": redirect_uri,
                },
                headers={"Accept": "application/json"},
            )
            if token_response.status_code != 200:
                return _callback_page(
                    "Mercado Libre rechazó el intercambio del código.", success=False
                )
            token_data = token_response.json()
            if not isinstance(token_data, dict):
                return _callback_page(
                    "Mercado Libre devolvió una respuesta OAuth inesperada.",
                    success=False,
                )
            access_token = token_data.get("access_token")
            refresh_token = token_data.get("refresh_token")
            external_id = token_data.get("user_id")
            expires_in = token_data.get("expires_in")
            if (
                not isinstance(access_token, str)
                or not access_token
                or not isinstance(refresh_token, str)
                or not refresh_token
                or external_id is None
                or not isinstance(expires_in, int)
                or expires_in <= 0
            ):
                return _callback_page(
                    "La respuesta de Mercado Libre no incluyó los datos OAuth requeridos.",
                    success=False,
                )

            profile_response = await client.get(
                ML_PROFILE_URL,
                headers={"Authorization": f"Bearer {access_token}"},
            )
            if profile_response.status_code != 200:
                return _callback_page(
                    "No se pudo verificar la cuenta autorizada.", success=False
                )
            profile = profile_response.json()
            if not isinstance(profile, dict) or str(profile.get("id")) != str(
                external_id
            ):
                return _callback_page(
                    "La cuenta autorizada no coincide con el usuario de los tokens.",
                    success=False,
                )
    except (httpx.HTTPError, ValueError):
        return _callback_page(
            "Hubo un problema de conexión con Mercado Libre.", success=False
        )

    credentials = {
        "access_token": access_token,
        "refresh_token": refresh_token,
        "expires_at": int(time.time()) + expires_in,
        "token_type": str(token_data.get("token_type", "Bearer")),
        "scope": str(token_data.get("scope", "")),
    }
    account = await session.scalar(
        select(Account).where(
            Account.user_id == oauth_state.user_id,
            Account.platform == "mercadolibre",
        )
    )
    encrypted_credentials = encrypt(json.dumps(credentials, separators=(",", ":")))
    if account is None:
        account = Account(
            user_id=oauth_state.user_id,
            platform="mercadolibre",
            external_id=str(external_id),
            credentials_enc=encrypted_credentials,
            status="connected",
        )
        session.add(account)
    else:
        account.external_id = str(external_id)
        account.credentials_enc = encrypted_credentials
        account.status = "connected"
    await session.commit()
    return _callback_page(
        "Cuenta verificada y tokens guardados cifrados.", success=True
    )


@router.post("/mercadolibre/refresh")
async def refresh_mercadolibre(
    user: CurrentUser,
    session: SessionDep,
) -> dict[str, str | int]:
    client_id, client_secret, _redirect_uri = _ml_config()
    account = await session.scalar(
        select(Account)
        .where(Account.user_id == user.id, Account.platform == "mercadolibre")
        .with_for_update()
    )
    if account is None or not account.credentials_enc:
        raise HTTPException(
            status_code=404, detail="Cuenta de Mercado Libre no conectada."
        )
    try:
        credentials = json.loads(decrypt(account.credentials_enc))
    except (ValueError, TypeError):
        raise HTTPException(
            status_code=409, detail="No se pudieron leer las credenciales guardadas."
        )
    refresh_token = credentials.get("refresh_token")
    if not isinstance(refresh_token, str) or not refresh_token:
        raise HTTPException(
            status_code=409,
            detail="Falta el refresh token; vuelve a autorizar la cuenta.",
        )

    try:
        async with httpx.AsyncClient(timeout=20.0, follow_redirects=False) as client:
            response = await client.post(
                ML_TOKEN_URL,
                data={
                    "grant_type": "refresh_token",
                    "client_id": client_id,
                    "client_secret": client_secret,
                    "refresh_token": refresh_token,
                },
                headers={"Accept": "application/json"},
            )
            if response.status_code != 200:
                raise HTTPException(
                    status_code=502,
                    detail="Mercado Libre no renovó los tokens; vuelve a autorizar la cuenta si el refresh token expiró.",
                )
            token_data = response.json()
            if not isinstance(token_data, dict):
                raise HTTPException(
                    status_code=502,
                    detail="Mercado Libre devolvió una respuesta OAuth inesperada.",
                )
    except (httpx.HTTPError, ValueError):
        raise HTTPException(
            status_code=502,
            detail="No se pudo conectar con Mercado Libre para renovar los tokens.",
        )

    new_access_token = token_data.get("access_token")
    new_refresh_token = token_data.get("refresh_token")
    expires_in = token_data.get("expires_in")
    if (
        not isinstance(new_access_token, str)
        or not new_access_token
        or not isinstance(new_refresh_token, str)
        or not new_refresh_token
        or not isinstance(expires_in, int)
        or expires_in <= 0
    ):
        raise HTTPException(
            status_code=502,
            detail="Mercado Libre no devolvió los nuevos tokens rotativos esperados.",
        )

    updated = {
        "access_token": new_access_token,
        "refresh_token": new_refresh_token,
        "expires_at": int(time.time()) + expires_in,
        "token_type": str(token_data.get("token_type", "Bearer")),
        "scope": str(token_data.get("scope", credentials.get("scope", ""))),
    }
    account.credentials_enc = encrypt(json.dumps(updated, separators=(",", ":")))
    account.status = "connected"
    await session.commit()
    return {"status": "connected", "expires_at": updated["expires_at"]}
