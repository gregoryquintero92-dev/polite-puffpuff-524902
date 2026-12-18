"""Gestión de cuentas conectadas (credenciales cifradas en reposo)."""

import json
from typing import Annotated, Any

from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from ..core.crypto import encrypt
from ..db.session import get_session
from ..models.orm import Account
from .auth import CurrentUser

router = APIRouter(prefix="/accounts", tags=["accounts"])


class AccountIn(BaseModel):
    platform: str
    external_id: str = ""
    credentials: dict[str, Any] = {}


@router.post("")
async def create_account(
    body: AccountIn,
    user: CurrentUser,
    session: Annotated[AsyncSession, Depends(get_session)],
) -> dict:
    enc = encrypt(json.dumps(body.credentials)) if body.credentials else ""
    status = "connected" if enc else "disconnected"
    note = ""
    # Verificación real para MercadoLibre.
    if body.platform == "mercadolibre" and body.credentials.get("access_token"):
        from ..integrations.mercadolibre import verify_token

        ok = await verify_token(body.credentials["access_token"])
        status = "connected" if ok else "disconnected"
        note = "" if ok else "Token inválido o sin permisos; no se marcó conectada."
    # Verificación real para Hotmart.
    elif body.platform == "hotmart" and body.credentials.get(
        "client_id"
    ) and body.credentials.get("client_secret"):
        from ..integrations.hotmart import verify as verify_hotmart

        ok = await verify_hotmart(
            body.credentials["client_id"], body.credentials["client_secret"]
        )
        status = "connected" if ok else "disconnected"
        note = (
            ""
            if ok
            else "Credenciales inválidas; no se marcó conectada."
        )
    # Verificación real para ClickBank.
    elif body.platform == "clickbank" and body.credentials.get(
        "dev_key"
    ) and body.credentials.get("api_key") and body.credentials.get("nickname"):
        from ..integrations.clickbank import verify as verify_clickbank

        ok = await verify_clickbank(
            body.credentials["dev_key"],
            body.credentials["api_key"],
            body.credentials["nickname"],
        )
        status = "connected" if ok else "disconnected"
        note = (
            ""
            if ok
            else "Claves o nickname inválidos; no se marcó conectada."
        )
    # Verificación real para AliExpress.
    elif body.platform == "aliexpress" and body.credentials.get(
        "app_key"
    ) and body.credentials.get("app_secret"):
        from ..integrations.aliexpress import verify as verify_ali

        ok = await verify_ali(
            body.credentials["app_key"],
            body.credentials["app_secret"],
            body.credentials.get("tracking_id", ""),
        )
        status = "connected" if ok else "disconnected"
        note = (
            ""
            if ok
            else "App Key/Secret inválidos o sin permiso de afiliado."
        )
    # Verificación real para Temu (vía Impact).
    elif body.platform == "temu" and body.credentials.get(
        "account_sid"
    ) and body.credentials.get("auth_token"):
        from ..integrations.temu import verify as verify_temu

        ok = await verify_temu(
            body.credentials["account_sid"],
            body.credentials["auth_token"],
        )
        status = "connected" if ok else "disconnected"
        note = (
            ""
            if ok
            else "Credenciales de Impact inválidas; no se marcó conectada."
        )
    # Verificación real para eBay.
    elif body.platform == "ebay" and body.credentials.get(
        "client_id"
    ) and body.credentials.get("client_secret"):
        from ..integrations.ebay import verify as verify_ebay

        ok = await verify_ebay(
            body.credentials["client_id"], body.credentials["client_secret"]
        )
        status = "connected" if ok else "disconnected"
        note = (
            ""
            if ok
            else "App ID/Cert ID inválidos; no se marcó conectada."
        )
    # Verificación real para Amazon.
    elif body.platform == "amazon" and body.credentials.get(
        "access_key"
    ) and body.credentials.get("secret_key") and body.credentials.get(
        "associate_tag"
    ):
        from ..integrations.amazon import verify as verify_amazon

        ok = await verify_amazon(
            body.credentials["access_key"],
            body.credentials["secret_key"],
            body.credentials["associate_tag"],
        )
        status = "connected" if ok else "disconnected"
        note = (
            ""
            if ok
            else "Credenciales AWS/Associate Tag inválidos."
        )
    # Verificación real para Awin.
    elif body.platform == "awin" and body.credentials.get("token"):
        from ..integrations.awin import verify as verify_awin

        ok = await verify_awin(body.credentials["token"])
        status = "connected" if ok else "disconnected"
        note = (
            ""
            if ok
            else "Token de Awin inválido; no se marcó conectada."
        )
    # Deduplicación: si ya existe cuenta de esa plataforma, actualizarla.
    existing = await session.scalar(
        select(Account).where(
            Account.user_id == user.id, Account.platform == body.platform
        )
    )
    if existing:
        existing.external_id = body.external_id
        existing.credentials_enc = enc
        existing.status = status
        acc = existing
    else:
        acc = Account(
            user_id=user.id,
            platform=body.platform,
            external_id=body.external_id,
            credentials_enc=enc,
            status=status,
        )
        session.add(acc)
    await session.commit()
    return {"id": acc.id, "platform": acc.platform, "status": acc.status, "note": note}


@router.get("")
async def list_accounts(
    user: CurrentUser,
    session: Annotated[AsyncSession, Depends(get_session)],
) -> list[dict]:
    rows = await session.scalars(
        select(Account).where(Account.user_id == user.id)
    )
    return [
        {"id": a.id, "platform": a.platform, "status": a.status}
        for a in rows
    ]


@router.delete("/{account_id}")
async def delete_account(
    account_id: str,
    user: CurrentUser,
    session: Annotated[AsyncSession, Depends(get_session)],
) -> dict:
    acc = await session.get(Account, account_id)
    if not acc or acc.user_id != user.id:
        raise HTTPException(status_code=404, detail="Cuenta no encontrada.")
    await session.delete(acc)
    await session.commit()
    return {"ok": True}