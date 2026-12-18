"""Endpoints de autenticación y autorización (roles)."""

from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer
from pydantic import BaseModel, EmailStr
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from ..core.security import create_access_token, hash_password, verify_password
from ..db.session import get_session
from ..models.orm import User

router = APIRouter(prefix="/auth", tags=["auth"])
oauth2 = OAuth2PasswordBearer(tokenUrl="/api/auth/login")
SessionDep = Annotated[AsyncSession, Depends(get_session)]

ROLE_RANK = {"member": 1, "admin": 2, "owner": 3}


class RegisterIn(BaseModel):
    email: EmailStr
    password: str


class LoginIn(BaseModel):
    email: EmailStr
    password: str


class TokenOut(BaseModel):
    access_token: str
    token_type: str = "bearer"


@router.post("/register", response_model=TokenOut, status_code=201)
async def register(body: RegisterIn, session: SessionDep) -> TokenOut:
    existing = await session.scalar(select(User).where(User.email == body.email))
    if existing:
        raise HTTPException(status_code=409, detail="El email ya está registrado.")
    # El primer usuario es owner; los siguientes, member.
    count = await session.scalar(select(User))
    role = "owner" if count is None else "member"
    user = User(
        email=body.email, hashed_password=hash_password(body.password), role=role
    )
    session.add(user)
    await session.commit()
    token = create_access_token(user.id, {"role": user.role})
    return TokenOut(access_token=token)


@router.post("/login", response_model=TokenOut)
async def login(body: LoginIn, session: SessionDep) -> TokenOut:
    user = await session.scalar(select(User).where(User.email == body.email))
    if not user or not verify_password(body.password, user.hashed_password):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED, detail="Credenciales inválidas."
        )
    token = create_access_token(user.id, {"role": user.role})
    return TokenOut(access_token=token)


async def current_user(
    token: Annotated[str, Depends(oauth2)], session: SessionDep
) -> User:
    from ..core.security import decode_access_token

    try:
        payload = decode_access_token(token)
    except Exception:
        raise HTTPException(status_code=401, detail="Token inválido.")
    user = await session.get(User, payload.get("sub"))
    if not user or not user.is_active:
        raise HTTPException(status_code=401, detail="Usuario no encontrado o inactivo.")
    return user


CurrentUser = Annotated[User, Depends(current_user)]


def require_role(min_role: str):
    """Dependencia que exige un rol mínimo (member < admin < owner)."""

    async def _dep(user: CurrentUser) -> User:
        if ROLE_RANK.get(user.role, 0) < ROLE_RANK[min_role]:
            raise HTTPException(status_code=403, detail="Permisos insuficientes.")
        return user

    return _dep


@router.get("/me")
async def me(user: CurrentUser) -> dict:
    return {"id": user.id, "email": user.email, "role": user.role}