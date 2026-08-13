"""Dependencias de FastAPI: resolución de tenant, autenticación y autorización.

Orden de middlewares/dependencias:
1. Resolver tenant por subdominio (Host) o header X-Tenant-Subdomain.
2. Establecer `current_tenant_id` en el contexto de la request.
3. Validar JWT y cargar el usuario (scoped al tenant).
4. Verificar permisos RBAC cuando la ruta lo requiera.
"""
from __future__ import annotations

from typing import List

from fastapi import Depends, Header, HTTPException, Request
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
import jwt
from sqlalchemy.orm import Session

from app.core.config import get_settings
from app.core.exceptions import UnauthorizedError, ForbiddenError, TenantNotFoundError
from app.core.security import decode_token
from app.domains.tenants.repository import TenantRepository
from app.domains.users.models import User
from app.domains.users.repository import UserRepository
from app.infrastructure.db.base import current_tenant_id
from app.infrastructure.db.session import get_db

settings = get_settings()
bearer_scheme = HTTPBearer(auto_error=False)


def resolve_tenant_id(db: Session, subdomain: str) -> int:
    tenant = TenantRepository(db).get_by_subdomain(subdomain)
    if not tenant:
        raise TenantNotFoundError(f"Institución no encontrada para subdominio '{subdomain}'")
    return tenant.id


def get_tenant(
    request: Request,
    x_tenant_subdomain: str | None = Header(default=None),
    db: Session = Depends(get_db),
) -> int:
    host = request.headers.get("host", "")
    subdomain = x_tenant_subdomain
    if not subdomain:
        parts = host.split(".")
        # colegio.educore.pe -> colegio ; localhost -> default
        if len(parts) > 2:
            subdomain = parts[0]
        else:
            subdomain = "demo"
    tenant_id = resolve_tenant_id(db, subdomain)
    current_tenant_id.set(tenant_id)
    request.state.tenant_id = tenant_id
    return tenant_id


def get_current_user(
    request: Request,
    credentials: HTTPAuthorizationCredentials = Depends(bearer_scheme),
    db: Session = Depends(get_db),
) -> User:
    if not credentials:
        raise UnauthorizedError("Token de acceso requerido")
    try:
        payload = decode_token(credentials.credentials)
    except jwt.PyJWTError:
        raise UnauthorizedError("Token inválido o expirado")
    if payload.get("type") != "access":
        raise UnauthorizedError("Token no es de acceso")
    # Capturar el tenant que la request resolvió (TenantMiddleware / get_tenant)
    # ANTES de que el token sobrescriba el contexto.
    request_tenant = getattr(request.state, "tenant_id", None)
    if request_tenant is None:
        request_tenant = current_tenant_id.get()
    tid = payload.get("tid")
    if tid:
        current_tenant_id.set(tid)
    user = UserRepository(db).get(int(payload["sub"]))
    if not user or not user.is_active:
        raise UnauthorizedError("Usuario no válido")
    # Verificación estricta del tenant: el token debe pertenecer al mismo
    # tenant que la request resolvió (header X-Tenant-Subdomain / Host).
    if request_tenant is not None and tid is not None and tid != request_tenant:
        raise ForbiddenError(
            "El token no pertenece a la institución de la solicitud"
        )
    return user


class RequirePermission:
    def __init__(self, *codes: str):
        self.codes = codes

    def __call__(self, user: User = Depends(get_current_user)) -> User:
        if user.is_superuser:
            return user
        granted = set()
        for role in user.roles:
            granted.update(p.code for p in role.permissions)
        if "*:*" in granted:
            return user
        for code in self.codes:
            mod = code.split(":")[0]
            if code in granted or f"{mod}:*" in granted:
                return user
        raise ForbiddenError(f"Permiso requerido: {', '.join(self.codes)}")
