from __future__ import annotations

from datetime import timedelta, datetime, timezone
from typing import Tuple

from jose import JWTError
from sqlalchemy.orm import Session

from app.core.config import get_settings
from app.core.exceptions import UnauthorizedError, ForbiddenError
from app.core.security import (
    create_access_token,
    create_refresh_token,
    decode_token,
    verify_password,
    create_random_token,
)
from app.domains.users.repository import UserRepository
from app.domains.users.models import User
from app.infrastructure.cache.redis import (
    store_refresh_token,
    revoke_refresh_token,
    is_refresh_valid,
)
from app.infrastructure.db.base import current_tenant_id

settings = get_settings()


class AuthService:
    def __init__(self, db: Session):
        self.db = db
        self.users = UserRepository(db)

    def authenticate(self, username: str, password: str, tenant_id: int) -> User:
        user = self.users.get_by_username(username, tenant_id)
        if not user:
            raise UnauthorizedError("Credenciales inválidas")
        if user.locked_until and user.locked_until > datetime.now(timezone.utc):
            raise ForbiddenError("Cuenta bloqueada temporalmente por intentos fallidos")
        if not verify_password(password, user.hashed_password):
            self.users.register_failed_login(user)
            self.db.commit()
            raise UnauthorizedError("Credenciales inválidas")
        if not user.is_active:
            raise ForbiddenError("Usuario inactivo")
        self.users.reset_failed_login(user)
        user.last_login = datetime.now(timezone.utc)
        self.db.commit()
        return user

    def issue_tokens(self, user: User) -> Tuple[str, str]:
        access = create_access_token(
            subject=str(user.id),
            tenant_id=user.tenant_id,
            role=user.roles[0].code if user.roles else "guest",
        )
        refresh = create_refresh_token(subject=str(user.id), tenant_id=user.tenant_id)
        payload = decode_token(refresh)
        if payload.get("jti"):
            ttl = settings.refresh_token_expire_days * 24 * 3600
            store_refresh_token(payload["jti"], user.id, ttl)
        return access, refresh

    def refresh(self, refresh_token: str) -> Tuple[str, str]:
        try:
            payload = decode_token(refresh_token)
        except JWTError:
            raise UnauthorizedError("Refresh token inválido")
        if payload.get("type") != "refresh":
            raise UnauthorizedError("Token no es de refresco")
        jti = payload.get("jti")
        if not is_refresh_valid(jti):
            raise UnauthorizedError("Refresh token revocado o expirado")
        # Establecer contexto de tenant para el repositorio scoped.
        if payload.get("tid"):
            current_tenant_id.set(payload["tid"])
        user = self.users.get(int(payload["sub"]))
        if not user or not user.is_active:
            raise UnauthorizedError("Usuario no válido")
        return self.issue_tokens(user)

    def logout(self, refresh_token: str) -> None:
        try:
            payload = decode_token(refresh_token)
            revoke_refresh_token(payload.get("jti"))
        except JWTError:
            pass
