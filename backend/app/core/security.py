"""Capa de seguridad: hashing, JWT y utilidades criptográficas.

Decisión técnica:
- Bcrypt para hashes de contraseña (lento a propósito -> resistente a brute force).
- JWT firmados (HS256) para access tokens de corta duración.
- Refresh tokens de larga duración almacenados en Redis (revocables).
- Generación de tokens de recuperación y 2FA con entropía criptográfica.
"""
from __future__ import annotations

from datetime import datetime, timedelta, timezone
from typing import Any, Dict

import jwt
from passlib.context import CryptContext

from app.core.config import get_settings

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")
settings = get_settings()


def hash_password(plain: str) -> str:
    return pwd_context.hash(plain)


def verify_password(plain: str, hashed: str) -> bool:
    return pwd_context.verify(plain, hashed)


def _now() -> datetime:
    return datetime.now(timezone.utc)


def create_access_token(subject: str, tenant_id: int, role: str, extra: Dict[str, Any] | None = None) -> str:
    expire = _now() + timedelta(minutes=settings.access_token_expire_minutes)
    payload: Dict[str, Any] = {
        "sub": subject,
        "tid": tenant_id,
        "role": role,
        "type": "access",
        "jti": create_random_token(16),
        "iat": _now(),
        "exp": expire,
    }
    if extra:
        payload.update(extra)
    return jwt.encode(payload, settings.secret_key, algorithm=settings.jwt_algorithm)


def create_refresh_token(subject: str, tenant_id: int) -> str:
    expire = _now() + timedelta(days=settings.refresh_token_expire_days)
    payload = {
        "sub": subject,
        "tid": tenant_id,
        "type": "refresh",
        "jti": create_random_token(16),
        "iat": _now(),
        "exp": expire,
    }
    return jwt.encode(payload, settings.secret_key, algorithm=settings.jwt_algorithm)


def decode_token(token: str) -> Dict[str, Any]:
    return jwt.decode(token, settings.secret_key, algorithms=[settings.jwt_algorithm])


def create_random_token(length: int = 32) -> str:
    import secrets

    return secrets.token_urlsafe(length)


def generate_mfa_secret(num_bytes: int = 20) -> str:
    """Secreto base32 para TOTP (RFC 6238), compatible con apps autenticadoras."""
    import base64
    import secrets

    return base64.b32encode(secrets.token_bytes(num_bytes)).decode().rstrip("=")


def _totp_code(secret: str, counter: int, digits: int = 6) -> str:
    """Genera el código TOTP de un contador dado (HMAC-SHA1, RFC 6238)."""
    import base64
    import hashlib
    import hmac
    import struct

    padding = (8 - len(secret) % 8) % 8
    key = base64.b32decode(secret + "=" * padding)
    msg = struct.pack(">Q", counter)
    digest = hmac.new(key, msg, hashlib.sha1).digest()
    offset = digest[-1] & 0x0F
    binary = struct.unpack(">I", digest[offset : offset + 4])[0] & 0x7FFFFFFF
    return str(binary % (10**digits)).zfill(digits)


def verify_totp(secret: str, code: str, window_steps: int = 1) -> bool:
    """Valida un código TOTP contra el secreto, con una ventana de ±N pasos."""
    import hmac
    import time

    if not code or not secret:
        return False
    now = int(time.time())
    step = 30
    for i in range(-window_steps, window_steps + 1):
        expected = _totp_code(secret, now // step + i)
        if hmac.compare_digest(expected, code):
            return True
    return False


def totp_provisioning_uri(secret: str, account: str, issuer: str = "EduCore ERP") -> str:
    """URI de aprovisionamiento (código QR) para apps como Google Authenticator."""
    from urllib.parse import quote

    return (
        f"otpauth://totp/{quote(issuer)}:{quote(account)}"
        f"?secret={secret}&issuer={quote(issuer)}"
    )
