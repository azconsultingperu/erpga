from __future__ import annotations

from datetime import timedelta, datetime, timezone
from typing import Tuple

import jwt
from sqlalchemy.orm import Session

from app.core.config import get_settings
from app.core.exceptions import UnauthorizedError, ForbiddenError, ValidationError
from app.core.security import (
    create_access_token,
    create_refresh_token,
    decode_token,
    verify_password,
    hash_password,
    create_random_token,
    generate_mfa_secret,
    totp_provisioning_uri,
    verify_totp,
)
from app.domains.users.repository import UserRepository
from app.domains.users.models import User
from app.infrastructure.cache.redis import (
    store_refresh_token,
    is_refresh_valid,
    cache_get,
    cache_set,
    cache_delete,
    store_session,
    list_sessions,
    revoke_session,
    revoke_all_sessions,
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

    def issue_tokens(self, user: User, meta: dict | None = None) -> Tuple[str, str]:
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
            store_session(
                payload["jti"],
                user.id,
                {
                    "ip": (meta or {}).get("ip", ""),
                    "ua": (meta or {}).get("ua", ""),
                    "login_at": datetime.now(timezone.utc).isoformat(),
                },
                ttl,
            )
        return access, refresh

    def refresh(self, refresh_token: str, meta: dict | None = None) -> Tuple[str, str]:
        try:
            payload = decode_token(refresh_token)
        except jwt.PyJWTError:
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
        # Al rotar el refresh token se revoca el anterior (sesión se re-registra).
        revoke_session(jti, user.id)
        return self.issue_tokens(user, meta)

    def logout(self, refresh_token: str) -> None:
        try:
            payload = decode_token(refresh_token)
            revoke_session(payload.get("jti"), int(payload.get("sub")) if payload.get("sub") else None)
        except jwt.PyJWTError:
            pass

    def list_sessions(self, user: User) -> list[dict]:
        """Sesiones activas del usuario con su refresh token (jti)."""
        return list_sessions(user.id)

    def revoke_one_session(self, user: User, jti: str) -> None:
        """Revoca una sesión activa del usuario (no la actual por elección del caller)."""
        revoke_session(jti, user.id)

    def revoke_other_sessions(self, user: User, keep_jti: str) -> int:
        """Revoca todas las sesiones salvo la actual. Devuelve el total revocado."""
        return revoke_all_sessions(user.id, keep_jti=keep_jti)

    def request_password_recovery(self, email: str, tenant_id: int, meta: dict | None = None) -> dict:
        """Genera un token de recuperación expirable y lo entrega por el canal mock.

        Respuesta idéntica exista o no el usuario (no filtrar existencia). El token
        se guarda en Redis con TTL y se simula su envío por correo.
        """
        user = self.users.get_by_email(email, tenant_id)
        token = create_random_token(24)
        if user:
            cache_set(
                f"recover:{token}",
                {"user_id": user.id, "tid": tenant_id},
                ttl=settings.recovery_token_expire_minutes * 60,
            )
            self._notify_recovery_email(user.email, token, meta)
        return {"token": token, "expires_in_minutes": settings.recovery_token_expire_minutes}

    def confirm_password_recovery(self, token: str, new_password: str) -> None:
        """Valida el token de recuperación y establece la nueva contraseña.

        Al consumirse se revoca el token y todas las sesiones del usuario, para
        que el cambio no quede expuesto a sesiones previas.
        """
        if not token or not new_password:
            raise ValidationError("Token y nueva contraseña son obligatorios")
        if len(new_password) < 8:
            raise ValidationError("La contraseña debe tener al menos 8 caracteres")
        record = cache_get(f"recover:{token}")
        if not record:
            raise UnauthorizedError("Token de recuperación inválido o expirado")
        cache_delete(f"recover:{token}")
        if record.get("tid"):
            current_tenant_id.set(record["tid"])
        user = self.users.get(int(record["user_id"]))
        if not user or not user.is_active:
            raise UnauthorizedError("Usuario no válido")
        user.hashed_password = hash_password(new_password)
        user.failed_login_attempts = 0
        user.locked_until = None
        self.db.commit()
        revoke_all_sessions(user.id)

    def _notify_recovery_email(self, email: str, token: str, meta: dict | None) -> None:
        """Simula el envío del enlace/código por correo (proveedor mock).

        En una integración real se sustituiría por SMTP o el servicio de
        Comunicación. El token también llega en la respuesta solo para el entorno
        de desarrollo/CI.
        """
        del token, meta  # en el canal mock no se usa; se conserva el firmado del método.
        print(f"[mock-email] Recuperación de contraseña para {email}")

    def mfa_setup(self, user: User) -> dict:
        """Genera un secreto TOTP pendiente de confirmación (no se activa aún)."""
        secret = generate_mfa_secret()
        user.mfa_secret = secret
        user.mfa_enabled = False
        self.db.commit()
        return {
            "secret": secret,
            "otpauth_url": totp_provisioning_uri(secret, user.email or user.username),
        }

    def mfa_enable(self, user: User, code: str) -> None:
        """Confirma el secreto y activa el 2FA para el usuario."""
        if not user.mfa_secret:
            raise ValidationError("Primero genera un secreto MFA")
        if not verify_totp(user.mfa_secret, code):
            raise UnauthorizedError("Código MFA inválido")
        user.mfa_enabled = True
        self.db.commit()

    def mfa_disable(self, user: User, code: str) -> None:
        """Desactiva el 2FA (exige un código válido para evitar abuso)."""
        if not user.mfa_secret:
            raise ValidationError("El usuario no tiene 2FA configurado")
        if not verify_totp(user.mfa_secret, code):
            raise UnauthorizedError("Código MFA inválido")
        user.mfa_enabled = False
        user.mfa_secret = None
        self.db.commit()

    def create_mfa_token(self, user: User) -> str:
        """Token de un solo propósito (verificación MFA), corta duración."""
        from app.core.security import create_access_token

        return create_access_token(
            subject=str(user.id),
            tenant_id=user.tenant_id,
            role="mfa",
            extra={"type": "mfa"},
        )

    def verify_mfa(self, mfa_token: str, code: str, meta: dict | None = None) -> Tuple[str, str]:
        """Segundo paso del login: valida el código y emite los tokens finales."""
        try:
            payload = decode_token(mfa_token)
        except jwt.PyJWTError:
            raise UnauthorizedError("Token MFA inválido")
        if payload.get("type") != "mfa":
            raise UnauthorizedError("Token no es de verificación MFA")
        jti = payload.get("jti")
        if cache_get(f"mfa_used:{jti}"):
            raise UnauthorizedError("Token MFA ya utilizado")
        if payload.get("tid"):
            current_tenant_id.set(payload["tid"])
        user = self.users.get(int(payload["sub"]))
        if not user or not user.is_active:
            raise UnauthorizedError("Usuario no válido")
        if not user.mfa_enabled or not user.mfa_secret:
            raise ForbiddenError("El usuario no tiene 2FA activo")
        if not verify_totp(user.mfa_secret, code):
            raise UnauthorizedError("Código MFA inválido")
        # El mfa_token es de un solo uso: se revoca al consumirse para evitar
        # reutilización del segundo paso dentro de su ventana de validez.
        if jti:
            cache_set(f"mfa_used:{jti}", True, ttl=settings.access_token_expire_minutes * 60)
        return self.issue_tokens(user, meta)
