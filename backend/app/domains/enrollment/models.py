"""Modelos del módulo Matrículas.

Soporta los tipos: nueva, renovación, reserva, traslado, retiro y reingreso.
El `codigo_qr` se genera automáticamente (token único) para trazabilidad e
impresión en comprobantes. La carga académica vincula asignaturas a la matrícula.
"""
from __future__ import annotations

from datetime import date

from sqlalchemy import (
    String, Text, Integer, Boolean, Date, Float, ForeignKey, UniqueConstraint,
)
from sqlalchemy.orm import Mapped, mapped_column

from app.core.security import create_random_token
from app.infrastructure.db.base import Base, TimestampMixin, TenantScopedMixin


class Matricula(Base, TimestampMixin, TenantScopedMixin):
    __tablename__ = "matriculas"

    id: Mapped[int] = mapped_column(primary_key=True)
    estudiante_id: Mapped[int] = mapped_column(ForeignKey("estudiantes.id", ondelete="CASCADE"), index=True)
    carrera_id: Mapped[int] = mapped_column(ForeignKey("carreras.id", ondelete="SET NULL"), index=True)
    periodo_id: Mapped[int | None] = mapped_column(ForeignKey("periodos.id", ondelete="SET NULL"), index=True)
    ciclo_id: Mapped[int | None] = mapped_column(ForeignKey("ciclos.id", ondelete="SET NULL"), index=True)
    turno_id: Mapped[int | None] = mapped_column(ForeignKey("turnos.id", ondelete="SET NULL"), index=True)
    modalidad_id: Mapped[int | None] = mapped_column(ForeignKey("modalidades.id", ondelete="SET NULL"), index=True)
    tipo_matricula_id: Mapped[int | None] = mapped_column(ForeignKey("tipos_matricula.id", ondelete="SET NULL"), index=True)
    fecha: Mapped[date] = mapped_column(Date, nullable=False)
    monto: Mapped[float] = mapped_column(Float, default=0)
    estado: Mapped[str] = mapped_column(String(20), default="nueva", index=True)
    codigo_qr: Mapped[str] = mapped_column(String(64), unique=True, default=lambda: create_random_token(16))
    contrato_url: Mapped[str | None] = mapped_column(Text)
    observacion: Mapped[str | None] = mapped_column(Text)

    __table_args__ = (
        UniqueConstraint("tenant_id", "codigo_qr", name="uq_matricula_tenant_qr"),
    )


class CargaAcademica(Base, TimestampMixin, TenantScopedMixin):
    __tablename__ = "carga_academica"

    id: Mapped[int] = mapped_column(primary_key=True)
    matricula_id: Mapped[int] = mapped_column(ForeignKey("matriculas.id", ondelete="CASCADE"), index=True)
    asignatura: Mapped[str] = mapped_column(String(160), nullable=False)
    docente_id: Mapped[int | None] = mapped_column(ForeignKey("docentes.id", ondelete="SET NULL"), index=True)
    ciclo_id: Mapped[int | None] = mapped_column(ForeignKey("ciclos.id", ondelete="SET NULL"), index=True)
