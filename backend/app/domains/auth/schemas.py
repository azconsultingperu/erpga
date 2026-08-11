from __future__ import annotations

from pydantic import BaseModel, EmailStr


class LoginRequest(BaseModel):
    username: str
    password: str
    # tenant resuelto por subdominio; en login cross-tenant se puede enviar.
    tenant_subdomain: str | None = None


class TokenResponse(BaseModel):
    access_token: str
    refresh_token: str
    token_type: str = "bearer"
    expires_in: int


class RefreshRequest(BaseModel):
    refresh_token: str


class RecoverRequest(BaseModel):
    email: str
    tenant_subdomain: str


class RecoverConfirm(BaseModel):
    token: str
    new_password: str
