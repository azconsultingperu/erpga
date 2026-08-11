"""Modelos del módulo Personas.

Diseño normalizado: un registro universal `personas` (la "parte") con columna
`tipo` (estudiante, docente, administrativo, padre, egresado) y tablas de
extensión 1:1 que contienen los atributos específicos de cada rol. Esto evita
redundancia y facilita que una misma persona pueda tener varios roles.
"""
from __future__ import annotations

from datetime import date

from sqlalchemy import (
    String, Text, Integer, Boolean, Date, ForeignKey, UniqueConstraint,
)
from sqlalchemy.orm import Mapped, mapped_column

from app.infrastructure.db.base import Base, TimestampMixin, TenantScopedMixin


class Persona(Base, TimestampMixin, TenantScopedMixin):
    __tablename__ = "personas"

    id: Mapped[int] = mapped_column(primary_key=True)
    tipo: Mapped[str] = mapped_column(String(20), nullable=False, index=True)
    tipo_documento: Mapped[str] = mapped_column(String(10), default="DNI")
    numero_documento: Mapped[str] = mapped_column(String(20), nullable=False)
    nombres: Mapped[str] = mapped_column(String(120), nullable=False)
    apellidos: Mapped[str] = mapped_column(String(120), nullable=False)
    fecha_nacimiento: Mapped[date | None] = mapped_column(Date)
    sexo: Mapped[str | None] = mapped_column(String(1))
    direccion: Mapped[str | None] = mapped_column(String(250))
    telefono: Mapped[str | None] = mapped_column(String(20))
    email: Mapped[str | None] = mapped_column(String(160), index=True)
    estado: Mapped[str] = mapped_column(String(20), default="activo")

    __table_args__ = (
        UniqueConstraint("tenant_id", "numero_documento", name="uq_persona_tenant_doc"),
    )


class Estudiante(Base, TimestampMixin, TenantScopedMixin):
    __tablename__ = "estudiantes"

    id: Mapped[int] = mapped_column(primary_key=True)
    persona_id: Mapped[int] = mapped_column(ForeignKey("personas.id", ondelete="CASCADE"), unique=True)
    codigo_matricula: Mapped[str] = mapped_column(String(30), nullable=False)
    carrera_id: Mapped[int | None] = mapped_column(ForeignKey("carreras.id", ondelete="SET NULL"), index=True)
    fecha_ingreso: Mapped[date] = mapped_column(Date, nullable=False)
    estado_academico: Mapped[str] = mapped_column(String(20), default="activo")

    __table_args__ = (
        UniqueConstraint("tenant_id", "codigo_matricula", name="uq_estudiante_tenant_codigo"),
    )


class Docente(Base, TimestampMixin, TenantScopedMixin):
    __tablename__ = "docentes"

    id: Mapped[int] = mapped_column(primary_key=True)
    persona_id: Mapped[int] = mapped_column(ForeignKey("personas.id", ondelete="CASCADE"), unique=True)
    codigo_docente: Mapped[str] = mapped_column(String(30), nullable=False)
    grado_academico: Mapped[str | None] = mapped_column(String(60))
    especialidad: Mapped[str | None] = mapped_column(String(120))
    fecha_ingreso: Mapped[date] = mapped_column(Date, nullable=False)
    activo: Mapped[bool] = mapped_column(Boolean, default=True)

    __table_args__ = (
        UniqueConstraint("tenant_id", "codigo_docente", name="uq_docente_tenant_codigo"),
    )


class Administrativo(Base, TimestampMixin, TenantScopedMixin):
    __tablename__ = "administrativos"

    id: Mapped[int] = mapped_column(primary_key=True)
    persona_id: Mapped[int] = mapped_column(ForeignKey("personas.id", ondelete="CASCADE"), unique=True)
    codigo: Mapped[str] = mapped_column(String(30), nullable=False)
    cargo: Mapped[str | None] = mapped_column(String(80))

    __table_args__ = (
        UniqueConstraint("tenant_id", "codigo", name="uq_admin_tenant_codigo"),
    )


class Padre(Base, TimestampMixin, TenantScopedMixin):
    __tablename__ = "padres"

    id: Mapped[int] = mapped_column(primary_key=True)
    persona_id: Mapped[int] = mapped_column(ForeignKey("personas.id", ondelete="CASCADE"), unique=True)
    parentesco: Mapped[str | None] = mapped_column(String(30))
    ocupacion: Mapped[str | None] = mapped_column(String(80))
    telefono_emergencia: Mapped[str | None] = mapped_column(String(20))


class Egresado(Base, TimestampMixin, TenantScopedMixin):
    __tablename__ = "egresados"

    id: Mapped[int] = mapped_column(primary_key=True)
    persona_id: Mapped[int] = mapped_column(ForeignKey("personas.id", ondelete="CASCADE"), unique=True)
    fecha_egreso: Mapped[date] = mapped_column(Date, nullable=False)
    resolucion: Mapped[str | None] = mapped_column(String(40))
    mencion: Mapped[str | None] = mapped_column(String(120))
