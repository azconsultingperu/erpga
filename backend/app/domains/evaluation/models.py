"""Modelos del módulo Evaluaciones.

Registra las evaluaciones por sección, las notas por estudiante y las actas
(cierre de notas). Los promedios y consolidados se calculan a partir de estas
tablas (ponderación por `peso`).
"""
from __future__ import annotations

from datetime import date

from sqlalchemy import (
    String, Text, Float, Date, Boolean, ForeignKey,
)
from sqlalchemy.orm import Mapped, mapped_column

from app.infrastructure.db.base import Base, TimestampMixin, TenantScopedMixin


class Evaluacion(Base, TimestampMixin, TenantScopedMixin):
    __tablename__ = "evaluaciones"

    id: Mapped[int] = mapped_column(primary_key=True)
    seccion_id: Mapped[int | None] = mapped_column(ForeignKey("secciones.id", ondelete="SET NULL"), index=True)
    nombre: Mapped[str] = mapped_column(String(160), nullable=False)
    tipo: Mapped[str] = mapped_column(String(20), default="examen")
    peso: Mapped[float] = mapped_column(Float, default=1)
    fecha: Mapped[date] = mapped_column(Date, nullable=False)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True)


class Nota(Base, TimestampMixin, TenantScopedMixin):
    __tablename__ = "notas"

    id: Mapped[int] = mapped_column(primary_key=True)
    evaluacion_id: Mapped[int] = mapped_column(ForeignKey("evaluaciones.id", ondelete="CASCADE"), index=True)
    estudiante_id: Mapped[int] = mapped_column(ForeignKey("estudiantes.id", ondelete="CASCADE"), index=True)
    nota: Mapped[float] = mapped_column(Float, default=0)


class Acta(Base, TimestampMixin, TenantScopedMixin):
    __tablename__ = "actas"

    id: Mapped[int] = mapped_column(primary_key=True)
    seccion_id: Mapped[int | None] = mapped_column(ForeignKey("secciones.id", ondelete="SET NULL"), index=True)
    periodo_id: Mapped[int | None] = mapped_column(ForeignKey("periodos.id", ondelete="SET NULL"), index=True)
    fecha: Mapped[date] = mapped_column(Date, nullable=False)
    estado: Mapped[str] = mapped_column(String(20), default="borrador")
