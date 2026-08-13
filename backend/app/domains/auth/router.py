from __future__ import annotations

from fastapi import APIRouter, Depends, Request, status
from sqlalchemy.orm import Session

from app.core.deps import get_tenant, get_current_user
from app.core.security import decode_token
from app.domains.auth.schemas import (
    LoginRequest,
    LoginResponse,
    MfaSetupResponse,
    MfaCodeRequest,
    MfaVerifyRequest,
    TokenResponse,
    RefreshRequest,
    RecoverRequest,
    RecoverConfirm,
    SessionRevokeRequest,
)
from app.domains.auth.service import AuthService
from app.domains.users.models import User
from app.infrastructure.db.session import get_db
from app.common.response import ApiResponse

router = APIRouter(prefix="/auth", tags=["Auth"])


def _client_meta(request: Request) -> dict:
    return {
        "ip": request.client.host if request.client else None,
        "ua": request.headers.get("user-agent"),
    }


def _audit(db: Session, user_id: int | None, action: str, request: Request, metadata: dict | None = None) -> None:
    """Escribe un registro de auditoría de seguridad sin cortar el flujo."""
    try:
        from app.domains.audit.service import AuditService

        AuditService(db).log(
            user_id=user_id,
            action=action,
            ip_address=request.client.host if request.client else None,
            user_agent=request.headers.get("user-agent"),
            metadata=metadata,
        )
    except Exception:
        db.rollback()


@router.post("/login", response_model=ApiResponse[LoginResponse])
def login(
    payload: LoginRequest,
    request: Request,
    db: Session = Depends(get_db),
    tenant_id: int = Depends(get_tenant),
):
    auth = AuthService(db)
    try:
        user = auth.authenticate(payload.username, payload.password, tenant_id)
    except Exception:
        _audit(db, None, "auth.login_failed", request, {"username": payload.username})
        raise
    if user.mfa_enabled:
        mfa_token = auth.create_mfa_token(user)
        _audit(db, user.id, "auth.login_mfa", request, {"username": payload.username})
        return ApiResponse(
            message="Se requiere verificación en dos pasos",
            data=LoginResponse(mfa_required=True, mfa_token=mfa_token),
        )
    access, refresh = auth.issue_tokens(user, meta=_client_meta(request))
    _audit(db, user.id, "auth.login", request, {"username": payload.username})
    return ApiResponse(
        message="Inicio de sesión exitoso",
        data=LoginResponse(
            access_token=access, refresh_token=refresh, expires_in=15 * 60
        ),
    )


@router.post("/mfa/verify", response_model=ApiResponse[TokenResponse])
def mfa_verify(payload: MfaVerifyRequest, request: Request, db: Session = Depends(get_db)):
    auth = AuthService(db)
    access, refresh = auth.verify_mfa(payload.mfa_token, payload.code, meta=_client_meta(request))
    try:
        sub = decode_token(payload.mfa_token).get("sub")
        user = auth.users.get(int(sub)) if sub else None
        _audit(db, user.id if user else None, "auth.mfa_verify", request)
    except Exception:
        pass
    return ApiResponse(
        message="Verificación exitosa",
        data=TokenResponse(access_token=access, refresh_token=refresh,
                            expires_in=15 * 60),
    )


@router.post("/mfa/setup", response_model=ApiResponse[MfaSetupResponse])
def mfa_setup(
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
):
    result = AuthService(db).mfa_setup(user)
    return ApiResponse(
        message="Secreto generado. Escanéalo y confírmalo con un código",
        data=MfaSetupResponse(**result),
    )


@router.post("/mfa/enable", response_model=ApiResponse[None])
def mfa_enable(
    payload: MfaCodeRequest,
    request: Request,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
):
    AuthService(db).mfa_enable(user, payload.code)
    _audit(db, user.id, "auth.mfa_enabled", request)
    return ApiResponse(message="Autenticación en dos pasos activada")


@router.post("/mfa/disable", response_model=ApiResponse[None])
def mfa_disable(
    payload: MfaCodeRequest,
    request: Request,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
):
    AuthService(db).mfa_disable(user, payload.code)
    _audit(db, user.id, "auth.mfa_disabled", request)
    return ApiResponse(message="Autenticación en dos pasos desactivada")


@router.post("/refresh", response_model=ApiResponse[TokenResponse])
def refresh(payload: RefreshRequest, request: Request, db: Session = Depends(get_db)):
    auth = AuthService(db)
    access, refresh = auth.refresh(payload.refresh_token, meta=_client_meta(request))
    try:
        sub = decode_token(payload.refresh_token).get("sub")
        _audit(db, int(sub) if sub else None, "auth.refresh", request)
    except Exception:
        pass
    return ApiResponse(
        message="Token renovado",
        data=TokenResponse(access_token=access, refresh_token=refresh,
                            expires_in=15 * 60),
    )


@router.post("/logout", response_model=ApiResponse[None])
def logout(payload: RefreshRequest, request: Request, db: Session = Depends(get_db)):
    AuthService(db).logout(payload.refresh_token)
    try:
        sub = decode_token(payload.refresh_token).get("sub")
        _audit(db, int(sub) if sub else None, "auth.logout", request)
    except Exception:
        pass
    return ApiResponse(message="Sesión cerrada")


@router.get("/sessions", response_model=ApiResponse[list])
def list_my_sessions(
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
):
    sessions = AuthService(db).list_sessions(user)
    return ApiResponse(message="Sesiones activas", data=sessions)


@router.delete("/sessions/{jti}", response_model=ApiResponse[None])
def revoke_my_session(
    jti: str,
    request: Request,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
):
    AuthService(db).revoke_one_session(user, jti)
    _audit(db, user.id, "auth.session_revoked", request, {"jti": jti})
    return ApiResponse(message="Sesión revocada")


@router.post("/sessions/revoke-others", response_model=ApiResponse[dict])
def revoke_others(
    payload: SessionRevokeRequest,
    request: Request,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
):
    revoked = AuthService(db).revoke_other_sessions(user, payload.keep_jti)
    _audit(db, user.id, "auth.sessions_revoked", request, {"revoked": revoked})
    return ApiResponse(message="Otras sesiones revocadas", data={"revoked": revoked})


@router.post("/recover", response_model=ApiResponse[dict])
def recover_request(
    payload: RecoverRequest,
    request: Request,
    db: Session = Depends(get_db),
    tenant_id: int = Depends(get_tenant),
):
    # En desarrollo el token viaja en la respuesta (proveedor mock). En
    # producción se entrega por correo y la respuesta no lo incluye.
    result = AuthService(db).request_password_recovery(
        payload.email, tenant_id, meta=_client_meta(request)
    )
    _audit(db, None, "auth.recovery_requested", request, {"email": payload.email})
    return ApiResponse(message="Si el correo existe, recibirás las instrucciones", data=result)


@router.post("/recover/confirm", response_model=ApiResponse[None])
def recover_confirm(payload: RecoverConfirm, request: Request, db: Session = Depends(get_db)):
    AuthService(db).confirm_password_recovery(payload.token, payload.new_password)
    _audit(db, None, "auth.recovery_confirmed", request)
    return ApiResponse(message="Contraseña actualizada. Inicia sesión con la nueva clave")
