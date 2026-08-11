"""Modelos del módulo Tesorería.

Cobertura: cajas, conceptos de cobro, pensiones (cuotas), pagos, descuentos,
becas, moras y comprobantes (facturación SUNAT-ready). Todos tenant-scoped.
"""
from __future__ import annotations

from datetime import date

from sqlalchemy import (
    String, Text, Integer, Float, Date, Boolean, ForeignKey, UniqueConstraint,
)
from sqlalchemy.orm import Mapped, mapped_column

from app.infrastructure.db.base import Base, TimestampMixin, TenantScopedMixin


class Caja(Base, TimestampMixin, TenantScopedMixin):
    __tablename__ = "cajas"

    id: Mapped[int] = mapped_column(primary_key=True)
    nombre: Mapped[str] = mapped_column(String(80), nullable=False)
    responsable: Mapped[str | None] = mapped_column(String(160))
    saldo_inicial: Mapped[float] = mapped_column(Float, default=0)
    saldo_actual: Mapped[float] = mapped_column(Float, default=0)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True)

    __table_args__ = (UniqueConstraint("tenant_id", "nombre", name="uq_caja_tenant_nombre"),)


class Concepto(Base, TimestampMixin, TenantScopedMixin):
    __tablename__ = "conceptos"

    id: Mapped[int] = mapped_column(primary_key=True)
    nombre: Mapped[str] = mapped_column(String(120), nullable=False)
    tipo: Mapped[str] = mapped_column(String(20), default="ingreso")
    monto_referencia: Mapped[float] = mapped_column(Float, default=0)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True)


class Pension(Base, TimestampMixin, TenantScopedMixin):
    __tablename__ = "pensiones"

    id: Mapped[int] = mapped_column(primary_key=True)
    estudiante_id: Mapped[int] = mapped_column(ForeignKey("estudiantes.id", ondelete="CASCADE"), index=True)
    periodo_id: Mapped[int | None] = mapped_column(ForeignKey("periodos.id", ondelete="SET NULL"), index=True)
    concepto_id: Mapped[int | None] = mapped_column(ForeignKey("conceptos.id", ondelete="SET NULL"), index=True)
    monto: Mapped[float] = mapped_column(Float, default=0)
    fecha_vencimiento: Mapped[date] = mapped_column(Date, nullable=False)
    fecha_pago: Mapped[date | None] = mapped_column(Date)
    monto_pagado: Mapped[float] = mapped_column(Float, default=0)
    estado: Mapped[str] = mapped_column(String(20), default="pendiente")


class Pago(Base, TimestampMixin, TenantScopedMixin):
    __tablename__ = "pagos"

    id: Mapped[int] = mapped_column(primary_key=True)
    estudiante_id: Mapped[int | None] = mapped_column(ForeignKey("estudiantes.id", ondelete="SET NULL"), index=True)
    concepto_id: Mapped[int | None] = mapped_column(ForeignKey("conceptos.id", ondelete="SET NULL"), index=True)
    caja_id: Mapped[int | None] = mapped_column(ForeignKey("cajas.id", ondelete="SET NULL"), index=True)
    monto: Mapped[float] = mapped_column(Float, default=0)
    fecha: Mapped[date] = mapped_column(Date, nullable=False)
    metodo_pago: Mapped[str] = mapped_column(String(20), default="efectivo")
    comprobante: Mapped[str | None] = mapped_column(String(40))
    referencia: Mapped[str | None] = mapped_column(String(120))


class Descuento(Base, TimestampMixin, TenantScopedMixin):
    __tablename__ = "descuentos"

    id: Mapped[int] = mapped_column(primary_key=True)
    nombre: Mapped[str] = mapped_column(String(120), nullable=False)
    porcentaje: Mapped[float] = mapped_column(Float, default=0)
    monto_fijo: Mapped[float] = mapped_column(Float, default=0)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True)


class Beca(Base, TimestampMixin, TenantScopedMixin):
    __tablename__ = "becas"

    id: Mapped[int] = mapped_column(primary_key=True)
    estudiante_id: Mapped[int] = mapped_column(ForeignKey("estudiantes.id", ondelete="CASCADE"), index=True)
    descripcion: Mapped[str | None] = mapped_column(String(200))
    porcentaje: Mapped[float] = mapped_column(Float, default=0)
    estado: Mapped[str] = mapped_column(String(20), default="activa")
    fecha_inicio: Mapped[date | None] = mapped_column(Date)
    fecha_fin: Mapped[date | None] = mapped_column(Date)


class Mora(Base, TimestampMixin, TenantScopedMixin):
    __tablename__ = "moras"

    id: Mapped[int] = mapped_column(primary_key=True)
    pension_id: Mapped[int] = mapped_column(ForeignKey("pensiones.id", ondelete="CASCADE"), index=True)
    monto: Mapped[float] = mapped_column(Float, default=0)
    fecha: Mapped[date] = mapped_column(Date, nullable=False)
    pagado: Mapped[bool] = mapped_column(Boolean, default=False)


class Comprobante(Base, TimestampMixin, TenantScopedMixin):
    __tablename__ = "comprobantes"

    id: Mapped[int] = mapped_column(primary_key=True)
    tipo: Mapped[str] = mapped_column(String(20), default="boleta")
    serie: Mapped[str] = mapped_column(String(10), nullable=False)
    numero: Mapped[int] = mapped_column(Integer, nullable=False)
    cliente: Mapped[str | None] = mapped_column(String(200))
    monto: Mapped[float] = mapped_column(Float, default=0)
    fecha: Mapped[date] = mapped_column(Date, nullable=False)
    estado: Mapped[str] = mapped_column(String(20), default="emitido")
    sunat_xml: Mapped[str | None] = mapped_column(Text)
