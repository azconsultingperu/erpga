"""Middleware de cabeceras de seguridad (defense in depth).

Mitiga XSS, clickjacking, MIME sniffing y refuerza transporte seguro.
En producción HSTS debe tener max-age alto y preload.

Implementado como middleware ASGI nativo (no ``BaseHTTPMiddleware``) para
preservar la propagación de ``contextvars`` entre el middleware y el endpoint.
"""
from __future__ import annotations


SECURITY_HEADERS = {
    "X-Content-Type-Options": "nosniff",
    "X-Frame-Options": "DENY",
    "Referrer-Policy": "no-referrer",
    "Cross-Origin-Opener-Policy": "same-origin",
    "Content-Security-Policy": (
        "default-src 'self'; "
        "img-src 'self' data: https:; "
        "style-src 'self' 'unsafe-inline'; "
        "script-src 'self' 'unsafe-inline' 'unsafe-eval'; "
        "font-src 'self' https: data:; "
        "connect-src 'self'"
    ),
    "Strict-Transport-Security": "max-age=63072000; includeSubDomains",
}


class SecurityHeadersMiddleware:
    def __init__(self, app):
        self.app = app

    async def __call__(self, scope, receive, send):
        if scope["type"] != "http":
            await self.app(scope, receive, send)
            return

        sent_headers = {}

        async def _send(message):
            if message["type"] == "http.response.start":
                for key, value in SECURITY_HEADERS.items():
                    message.setdefault("headers", []).append(
                        (key.lower().encode(), value.encode())
                    )
            await send(message)

        await self.app(scope, receive, _send)
