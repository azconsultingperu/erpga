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
