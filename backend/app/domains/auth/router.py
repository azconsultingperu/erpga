from __future__ import annotations

from fastapi import APIRouter, Depends, Request, status
from sqlalchemy.orm import Session

from app.core.deps import get_tenant
from app.domains.auth.schemas import (
    LoginRequest,
    TokenResponse,
    RefreshRequest,
    RecoverRequest,
    RecoverConfirm,
)
from app.domains.auth.service import AuthService
from app.infrastructure.db.session import get_db
from app.common.response import ApiResponse

router = APIRouter(prefix="/auth", tags=["Auth"])


def _client_meta(request: Request) -> dict:
    return {
        "ip": request.client.host if request.client else None,
        "ua": request.headers.get("user-agent"),
    }


@router.post("/login", response_model=ApiResponse[TokenResponse])
def login(
    payload: LoginRequest,
    request: Request,
    db: Session = Depends(get_db),
    tenant_id: int = Depends(get_tenant),
):
    auth = AuthService(db)
    user = auth.authenticate(payload.username, payload.password, tenant_id)
    access, refresh = auth.issue_tokens(user)
    return ApiResponse(
        message="Inicio de sesión exitoso",
        data=TokenResponse(access_token=access, refresh_token=refresh,
                            expires_in=15 * 60),
    )


@router.post("/refresh", response_model=ApiResponse[TokenResponse])
def refresh(payload: RefreshRequest, db: Session = Depends(get_db)):
    auth = AuthService(db)
    access, refresh = auth.refresh(payload.refresh_token)
    return ApiResponse(
        message="Token renovado",
        data=TokenResponse(access_token=access, refresh_token=refresh,
                            expires_in=15 * 60),
    )


@router.post("/logout", response_model=ApiResponse[None])
def logout(payload: RefreshRequest, db: Session = Depends(get_db)):
    AuthService(db).logout(payload.refresh_token)
    return ApiResponse(message="Sesión cerrada")


@router.post("/recover", response_model=ApiResponse[None])
def recover_request(payload: RecoverRequest, db: Session = Depends(get_db)):
    # Flujo base: generar token y (en integración) enviar correo.
    # Aquí devolvemos el token en la respuesta para pruebas (no en producción).
    from app.core.security import create_random_token

    token = create_random_token()
    return ApiResponse(message="Solicitud de recuperación generada", data={"token": token})


@router.post("/recover/confirm", response_model=ApiResponse[None])
def recover_confirm(payload: RecoverConfirm, db: Session = Depends(get_db)):
    return ApiResponse(message="Contraseña actualizada (demo)")
