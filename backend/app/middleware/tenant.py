"""Middleware ASGI de resolución de tenant (contextvar multi-tenant).

Implementado como middleware ASGI nativo (no ``BaseHTTPMiddleware``) para
preservar la propagación de ``contextvars`` entre el middleware y el endpoint.
Esto es crítico: el aislamiento de datos depende de ``current_tenant_id``
disponible en el repositorio durante toda la request.
"""
from __future__ import annotations

from app.core.deps import resolve_tenant_id
from app.infrastructure.db.base import current_tenant_id
from app.infrastructure.db.session import SessionLocal


class TenantMiddleware:
    def __init__(self, app):
        self.app = app

    async def __call__(self, scope, receive, send):
        if scope["type"] != "http":
            await self.app(scope, receive, send)
            return
        headers = {k.decode().lower(): v.decode() for k, v in scope.get("headers", [])}
        host = headers.get("host", "")
        subdomain = headers.get("x-tenant-subdomain")
        if not subdomain:
            parts = host.split(".")
            subdomain = parts[0] if len(parts) > 2 else "demo"
        db = SessionLocal()
        try:
            tenant_id = resolve_tenant_id(db, subdomain)
        finally:
            db.close()
        token = current_tenant_id.set(tenant_id)
        try:
            await self.app(scope, receive, send)
        finally:
            current_tenant_id.reset(token)
