"""Cifrado simétrico de credenciales en reposo (Fernet).

La clave se deriva de SECRET_KEY para no gestionar un secreto adicional.
"""

import base64
import hashlib

from cryptography.fernet import Fernet

from .config import get_settings

_fernet: Fernet | None = None


def _get_fernet() -> Fernet:
    global _fernet
    if _fernet is None:
        secret = get_settings().secret_key.encode("utf-8")
        digest = hashlib.sha256(secret).digest()
        key = base64.urlsafe_b64encode(digest)
        _fernet = Fernet(key)
    return _fernet


def encrypt(plaintext: str) -> str:
    if not plaintext:
        return ""
    return _get_fernet().encrypt(plaintext.encode("utf-8")).decode("ascii")


def decrypt(token: str) -> str:
    if not token:
        return ""
    return _get_fernet().decrypt(token.encode("ascii")).decode("utf-8")