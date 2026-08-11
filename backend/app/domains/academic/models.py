"""Modelos del módulo Académico.

Estructura curricular: cursos → mallas (plan de estudios) con su detalle por
ciclo, competencias y resultados de aprendizaje, secciones (aulas/docente) y
horarios. Todo tenant-scoped y con FKs coherentes con Configuración/Personas.
"""
from __future__ import annotations

from datetime import time

from sqlalchemy import (
    String, Text, Integer, Boolean, Time, ForeignKey, UniqueConstraint,
)
from sqlalchemy.orm import Mapped, mapped_column

from app.infrastructure.db.base import Base, TimestampMixin, TenantScopedMixin


class Curso(Base, TimestampMixin, TenantScopedMixin):
    __tablename__ = "cursos"

    id: Mapped[int] = mapped_column(primary_key=True)
    codigo: Mapped[str] = mapped_column(String(20), nullable=False)
    nombre: Mapped[str] = mapped_column(String(160), nullable=False)
    carrera_id: Mapped[int | None] = mapped_column(ForeignKey("carreras.id", ondelete="SET NULL"), index=True)
    ciclo_id: Mapped[int | None] = mapped_column(ForeignKey("ciclos.id", ondelete="SET NULL"), index=True)
    creditos: Mapped[int] = mapped_column(Integer, default=3)
    horas_teoria: Mapped[int] = mapped_column(Integer, default=0)
    horas_practica: Mapped[int] = mapped_column(Integer, default=0)
    tipo: Mapped[str] = mapped_column(String(20), default="obligatorio")
    is_active: Mapped[bool] = mapped_column(Boolean, default=True)

    __table_args__ = (UniqueConstraint("tenant_id", "codigo", name="uq_curso_tenant_codigo"),)


class Malla(Base, TimestampMixin, TenantScopedMixin):
    __tablename__ = "mallas"

    id: Mapped[int] = mapped_column(primary_key=True)
    carrera_id: Mapped[int | None] = mapped_column(ForeignKey("carreras.id", ondelete="SET NULL"), index=True)
    nombre: Mapped[str] = mapped_column(String(160), nullable=False)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True)


class MallaDetalle(Base, TimestampMixin, TenantScopedMixin):
    __tablename__ = "malla_detalle"

    id: Mapped[int] = mapped_column(primary_key=True)
    malla_id: Mapped[int] = mapped_column(ForeignKey("mallas.id", ondelete="CASCADE"), index=True)
    curso_id: Mapped[int | None] = mapped_column(ForeignKey("cursos.id", ondelete="SET NULL"), index=True)
    ciclo_id: Mapped[int | None] = mapped_column(ForeignKey("ciclos.id", ondelete="SET NULL"), index=True)
    tipo: Mapped[str] = mapped_column(String(20), default="obligatorio")


class Competencia(Base, TimestampMixin, TenantScopedMixin):
    __tablename__ = "competencias"

    id: Mapped[int] = mapped_column(primary_key=True)
    nombre: Mapped[str] = mapped_column(String(160), nullable=False)
    descripcion: Mapped[str | None] = mapped_column(Text)
    curso_id: Mapped[int | None] = mapped_column(ForeignKey("cursos.id", ondelete="SET NULL"), index=True)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True)


class ResultadoAprendizaje(Base, TimestampMixin, TenantScopedMixin):
    __tablename__ = "resultados_aprendizaje"

    id: Mapped[int] = mapped_column(primary_key=True)
    competencia_id: Mapped[int] = mapped_column(ForeignKey("competencias.id", ondelete="CASCADE"), index=True)
    descripcion: Mapped[str] = mapped_column(Text, nullable=False)


class Seccion(Base, TimestampMixin, TenantScopedMixin):
    __tablename__ = "secciones"

    id: Mapped[int] = mapped_column(primary_key=True)
    curso_id: Mapped[int | None] = mapped_column(ForeignKey("cursos.id", ondelete="SET NULL"), index=True)
    nombre: Mapped[str] = mapped_column(String(20), nullable=False)
    docente_id: Mapped[int | None] = mapped_column(ForeignKey("docentes.id", ondelete="SET NULL"), index=True)
    turno_id: Mapped[int | None] = mapped_column(ForeignKey("turnos.id", ondelete="SET NULL"), index=True)
    capacidad: Mapped[int] = mapped_column(Integer, default=30)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True)


class Horario(Base, TimestampMixin, TenantScopedMixin):
    __tablename__ = "horarios"

    id: Mapped[int] = mapped_column(primary_key=True)
    seccion_id: Mapped[int] = mapped_column(ForeignKey("secciones.id", ondelete="CASCADE"), index=True)
    dia: Mapped[int] = mapped_column(Integer, nullable=False)  # 1=Lun..7=Dom
    hora_inicio: Mapped[time] = mapped_column(Time, nullable=False)
    hora_fin: Mapped[time] = mapped_column(Time, nullable=False)
    aula_id: Mapped[int | None] = mapped_column(ForeignKey("aulas.id", ondelete="SET NULL"), index=True)
