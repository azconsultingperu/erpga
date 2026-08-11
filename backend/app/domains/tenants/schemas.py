from __future__ import annotations

from pydantic import BaseModel, ConfigDict, EmailStr


class TenantCreate(BaseModel):
    name: str
    legal_name: str | None = None
    subdomain: str
    ruc: str | None = None
    primary_color: str = "#0d6efd"
    timezone: str = "America/Lima"
    locale: str = "es_PE"
    plan: str = "pro"


class TenantUpdate(BaseModel):
    name: str | None = None
    legal_name: str | None = None
    logo_url: str | None = None
    primary_color: str | None = None
    timezone: str | None = None
    locale: str | None = None
    is_active: bool | None = None


class TenantOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    name: str
    legal_name: str | None
    subdomain: str
    ruc: str | None
    logo_url: str | None
    primary_color: str
    timezone: str
    locale: str
    is_active: bool
    plan: str
