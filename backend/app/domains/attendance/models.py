"""Modelos del módulo Asistencia.

Control diario de asistencia de estudiantes y docentes, con justificaciones
y soporte de archivos (excusa médica, etc.) listos para almacenamiento S3.
"""
from __future__ import annotations

from datetime import date, time

from sqlalchemy import (
    String, Text, Time, Date, ForeignKey,
)
from sqlalchemy.orm import Mapped, mapped_column

from app.infrastructure.db.base import Base, TimestampMixin, TenantScopedMixin


class AsistenciaEstudiante(Base, TimestampMixin, TenantScopedMixin):
    __tablename__ = "asistencia_estudiantes"

    id: Mapped[int] = mapped_column(primary_key=True)
    estudiante_id: Mapped[int] = mapped_column(ForeignKey("estudiantes.id", ondelete="CASCADE"), index=True)
    seccion_id: Mapped[int | None] = mapped_column(ForeignKey("secciones.id", ondelete="SET NULL"), index=True)
    fecha: Mapped[date] = mapped_column(Date, nullable=False)
    estado: Mapped[str] = mapped_column(String(20), default="presente")


class AsistenciaDocente(Base, TimestampMixin, TenantScopedMixin):
    __tablename__ = "asistencia_docentes"

    id: Mapped[int] = mapped_column(primary_key=True)
    docente_id: Mapped[int] = mapped_column(ForeignKey("docentes.id", ondelete="CASCADE"), index=True)
    fecha: Mapped[date] = mapped_column(Date, nullable=False)
    hora_entrada: Mapped[time | None] = mapped_column(Time)
    hora_salida: Mapped[time | None] = mapped_column(Time)
    estado: Mapped[str] = mapped_column(String(20), default="presente")


class Justificacion(Base, TimestampMixin, TenantScopedMixin):
    __tablename__ = "justificaciones"

    id: Mapped[int] = mapped_column(primary_key=True)
    asistencia_id: Mapped[int | None] = mapped_column(ForeignKey("asistencia_estudiantes.id", ondelete="CASCADE"), index=True)
    estudiante_id: Mapped[int | None] = mapped_column(ForeignKey("estudiantes.id", ondelete="CASCADE"), index=True)
    motivo: Mapped[str] = mapped_column(Text, nullable=False)
    estado: Mapped[str] = mapped_column(String(20), default="pendiente")
    archivo_url: Mapped[str | None] = mapped_column(Text)
