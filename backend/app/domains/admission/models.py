"""Modelos del módulo Admisión.

Cubre el proceso de postulación: inscripción, evaluaciones (notas ponderadas),
resultado (admisión/resolución) y documentos del expediente.
"""
from __future__ import annotations

from datetime import date

from sqlalchemy import (
    String, Text, Integer, Boolean, Date, Float, ForeignKey, UniqueConstraint,
)
from sqlalchemy.orm import Mapped, mapped_column

from app.infrastructure.db.base import Base, TimestampMixin, TenantScopedMixin


class Inscripcion(Base, TimestampMixin, TenantScopedMixin):
    __tablename__ = "inscripciones"

    id: Mapped[int] = mapped_column(primary_key=True)
    persona_id: Mapped[int] = mapped_column(ForeignKey("personas.id", ondelete="CASCADE"), index=True)
    carrera_id: Mapped[int] = mapped_column(ForeignKey("carreras.id", ondelete="SET NULL"), index=True)
    periodo_id: Mapped[int] = mapped_column(ForeignKey("periodos.id", ondelete="SET NULL"), index=True)
    fecha: Mapped[date] = mapped_column(Date, nullable=False)
    estado: Mapped[str] = mapped_column(String(20), default="pendiente")
    puntaje: Mapped[float] = mapped_column(Float, default=0)
    observacion: Mapped[str | None] = mapped_column(Text)


class AdmisionEvaluacion(Base, TimestampMixin, TenantScopedMixin):
    __tablename__ = "admision_evaluaciones"

    id: Mapped[int] = mapped_column(primary_key=True)
    inscripcion_id: Mapped[int] = mapped_column(ForeignKey("inscripciones.id", ondelete="CASCADE"), index=True)
    nombre: Mapped[str] = mapped_column(String(120), nullable=False)
    nota: Mapped[float] = mapped_column(Float, default=0)
    peso: Mapped[float] = mapped_column(Float, default=1)


class AdmisionResultado(Base, TimestampMixin, TenantScopedMixin):
    __tablename__ = "admision_resultados"

    id: Mapped[int] = mapped_column(primary_key=True)
    inscripcion_id: Mapped[int] = mapped_column(ForeignKey("inscripciones.id", ondelete="CASCADE"), unique=True)
    admitido: Mapped[bool] = mapped_column(Boolean, default=False)
    resolucion: Mapped[str | None] = mapped_column(String(40))
    observacion: Mapped[str | None] = mapped_column(Text)


class Documento(Base, TimestampMixin, TenantScopedMixin):
    __tablename__ = "documentos"

    id: Mapped[int] = mapped_column(primary_key=True)
    persona_id: Mapped[int] = mapped_column(ForeignKey("personas.id", ondelete="CASCADE"), index=True)
    tipo_documento: Mapped[str] = mapped_column(String(60), nullable=False)
    archivo_url: Mapped[str | None] = mapped_column(Text)
    verificado: Mapped[bool] = mapped_column(Boolean, default=False)
