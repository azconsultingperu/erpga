"""Cliente de Redis para cache, rate limiting y gestión de refresh tokens.

Justificación: Redis desacopla el estado de sesión del backend, permitiendo
escalar horizontalmente (varios workers) sin acoplar la memoria de proceso.
"""
from __future__ import annotations

import json
from typing import Any, Optional

from redis import Redis

from app.core.config import get_settings

settings = get_settings()

redis_client: Redis = Redis.from_url(settings.redis_url, decode_responses=True)


def cache_set(key: str, value: Any, ttl: int = 300) -> None:
    try:
        redis_client.set(key, json.dumps(value), ex=ttl)
    except Exception:
        # Degradación elegante: sin Redis el cache no opera, pero la app sigue.
        pass


def cache_get(key: str) -> Optional[Any]:
    try:
        raw = redis_client.get(key)
    except Exception:
        return None
    return json.loads(raw) if raw else None


def cache_delete(key: str) -> None:
    try:
        redis_client.delete(key)
    except Exception:
        pass


def store_refresh_token(jti: str, user_id: int, ttl: int) -> None:
    try:
        redis_client.set(f"refresh:{jti}", str(user_id), ex=ttl)
    except Exception:
        # Si Redis no está disponible, el refresh token no es revocable en
        # caliente pero sigue siendo válido por su firma JWT (fail-open).
        pass


def revoke_refresh_token(jti: str) -> None:
    try:
        redis_client.delete(f"refresh:{jti}")
    except Exception:
        pass


def is_refresh_valid(jti: str) -> bool:
    try:
        return redis_client.exists(f"refresh:{jti}") == 1
    except Exception:
        # Redis caído -> no podemos verificar revocación: fail-open controlado.
        return True


def increment_rate_counter(key: str, window: int = 60) -> int:
    try:
        pipe = redis_client.pipeline()
        pipe.incr(key)
        pipe.expire(key, window)
        result = pipe.execute()
        return result[0]
    except Exception:
        return 0
