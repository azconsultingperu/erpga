"""Cliente de Redis para cache, rate limiting y gestión de refresh tokens.

Redis mantiene el estado de sesión fuera del proceso del backend, así varios
workers pueden compartirlo sin depender de la memoria local.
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


def is_refresh_valid(jti: str) -> bool:
    try:
        return redis_client.exists(f"refresh:{jti}") == 1
    except Exception:
        # Redis caído -> no podemos verificar revocación: fail-open controlado.
        return True


def store_session(jti: str, user_id: int, meta: dict, ttl: int) -> None:
    """Registra la sesión en el índice por usuario (para listar/revocar)."""
    try:
        redis_client.hset(f"session:{user_id}:{jti}", mapping=meta)
        redis_client.expire(f"session:{user_id}:{jti}", ttl)
    except Exception:
        pass


def list_sessions(user_id: int) -> list[dict]:
    """Devuelve las sesiones activas del usuario (una por jti de refresh)."""
    sessions = []
    try:
        keys = redis_client.scan_iter(match=f"session:{user_id}:*", count=100)
        for key in keys:
            jti = key.decode() if isinstance(key, bytes) else key
            jti = jti.rsplit(":", 1)[1]
            meta = redis_client.hgetall(key)
            meta = {k.decode() if isinstance(k, bytes) else k: (v.decode() if isinstance(v, bytes) else v) for k, v in meta.items()}
            meta["jti"] = jti
            sessions.append(meta)
    except Exception:
        pass
    return sessions


def revoke_session(jti: str, user_id: int | None = None) -> None:
    """Revoca la sesión: borra el refresh token y el índice por usuario."""
    try:
        redis_client.delete(f"refresh:{jti}")
    except Exception:
        pass
    if user_id is not None:
        try:
            redis_client.delete(f"session:{user_id}:{jti}")
        except Exception:
            pass


def revoke_all_sessions(user_id: int, keep_jti: str | None = None) -> int:
    """Revoca todas las sesiones del usuario, opcionalmente conservando una.

    Devuelve cuántas sesiones se revocaron. Se usa al cambiar la contraseña.
    """
    revoked = 0
    try:
        keys = list(redis_client.scan_iter(match=f"session:{user_id}:*", count=100))
        for key in keys:
            jti = key.decode() if isinstance(key, bytes) else key
            jti = jti.rsplit(":", 1)[1]
            if keep_jti and jti == keep_jti:
                continue
            redis_client.delete(f"refresh:{jti}")
            redis_client.delete(key)
            revoked += 1
    except Exception:
        pass
    return revoked


def increment_rate_counter(key: str, window: int = 60) -> int:
    try:
        pipe = redis_client.pipeline()
        pipe.incr(key)
        pipe.expire(key, window)
        result = pipe.execute()
        return result[0]
    except Exception:
        return 0
