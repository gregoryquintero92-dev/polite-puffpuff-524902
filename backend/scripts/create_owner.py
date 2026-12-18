"""Crea la primera cuenta owner de forma interactiva, sin claves en el código."""

import asyncio
import getpass

from sqlalchemy import select

from src.core.security import hash_password
from src.db.session import SessionLocal, init_db
from src.models.orm import User


def valid_email(value: str) -> bool:
    return "@" in value and "." in value.rsplit("@", 1)[-1] and " " not in value


async def main() -> None:
    await init_db()
    email = input("Correo para la cuenta owner: ").strip().lower()
    if not valid_email(email):
        raise SystemExit("El correo no parece válido.")
    password = getpass.getpass("Contraseña (mínimo 12 caracteres): ")
    confirm = getpass.getpass("Repite la contraseña: ")
    if len(password) < 12:
        raise SystemExit("Usa una contraseña de al menos 12 caracteres.")
    if password != confirm:
        raise SystemExit("Las contraseñas no coinciden.")

    async with SessionLocal() as session:
        existing = await session.scalar(select(User).limit(1))
        if existing:
            raise SystemExit("Ya hay una cuenta registrada; no se creó otra cuenta owner.")
        user = User(email=email, hashed_password=hash_password(password), role="owner")
        session.add(user)
        await session.commit()
    print("Cuenta owner creada. La contraseña no se guardó ni se mostró en pantalla.")


if __name__ == "__main__":
    asyncio.run(main())
