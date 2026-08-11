"""Rate limiting por IP (protección contra fuerza bruta y abuso).

Usa Redis con ventana deslizante simple (contador por minuto). Se excluyen
rutas de salud. Si Redis no está disponible, se aplica un fallback en memoria
para no romper la disponibilidad (degradación elegante).

Implementado como middleware ASGI nativo (no ``BaseHTTPMiddleware``) para
preservar la propagación de ``contextvars`` entre el middleware y el endpoint.
"""
from __future__ import annotations

import time
from collections import defaultdict

from starlette.responses import Response

from app.core.config import get_settings
from app.infrastructure.cache.redis import redis_client

settings = get_settings()

# Fallback en memoria: ip -> lista de timestamps de la ventana actual.
_local_hits: dict[str, list[float]] = defaultdict(list)
_LOCAL_WINDOW = 60


def _allowed(ident: str, limit: int) -> bool:
    now = time.time()
    try:
        key = f"ratelimit:{ident}"
        count = redis_client.incr(key)
        if count == 1:
            redis_client.expire(key, _LOCAL_WINDOW)
        return count <= limit
    except Exception:
        # Redis caído -> fallback en memoria.
        hits = _local_hits[ident]
        hits[:] = [t for t in hits if now - t < _LOCAL_WINDOW]
        hits.append(now)
        return len(hits) <= limit


class RateLimitMiddleware:
    def __init__(self, app):
        self.app = app

    async def __call__(self, scope, receive, send):
        if scope["type"] != "http":
            await self.app(scope, receive, send)
            return

        path = scope.get("path", "")
        if path in ("/health", "/docs", "/openapi.json", "/redoc"):
            await self.app(scope, receive, send)
            return

        client = scope.get("client")
        ident = client[0] if client else "anon"
        if not _allowed(ident, settings.rate_limit_per_minute):
            response = Response(
                content='{"success":false,"code":"RATE_LIMITED","message":"Demasiadas solicitudes. Intente mas tarde."}',
                status_code=429,
                media_type="application/json",
            )
            await response(scope, receive, send)
            return

        await self.app(scope, receive, send)
