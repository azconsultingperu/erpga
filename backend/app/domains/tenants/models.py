"""Modelo de Tenant (Institución).

El Tenant NO es tenant-scoped: es la raíz del aislamiento. Cada institución
(colegio, universidad, etc.) es un registro global resuelto por subdominio.
"""
from __future__ import annotations

from sqlalchemy import Boolean, String, Text
from sqlalchemy.orm import Mapped, mapped_column

from app.infrastructure.db.base import Base, TimestampMixin


class Tenant(Base, TimestampMixin):
    __tablename__ = "tenants"

    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(String(160), nullable=False)
    legal_name: Mapped[str | None] = mapped_column(String(200))
    subdomain: Mapped[str] = mapped_column(String(63), unique=True, nullable=False, index=True)
    ruc: Mapped[str | None] = mapped_column(String(20))
    logo_url: Mapped[str | None] = mapped_column(Text)
    primary_color: Mapped[str] = mapped_column(String(7), default="#0d6efd")
    timezone: Mapped[str] = mapped_column(String(64), default="America/Lima")
    locale: Mapped[str] = mapped_column(String(10), default="es_PE")
    is_active: Mapped[bool] = mapped_column(Boolean, default=True)
    # Plan comercial (SaaS): free, pro, enterprise
    plan: Mapped[str] = mapped_column(String(20), default="pro")
