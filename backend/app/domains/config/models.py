"""Modelos del módulo Configuración (todas tenant-scoped).

Catálogo estructural de la institución. Tablas:
sedes, carreras, especialidades, programas, periodos, semestres, ciclos,
aulas, turnos, modalidades, tipos_matricula, parametros_generales.

Relaciones FK: carrera→sede, especialidad/programa→carrera, semestre→periodo,
aula→sede. Se usan columnas FK (sin relaciones ORM pesadas) para mantener
rendimiento y desacoplamiento.
"""
from __future__ import annotations

from datetime import date, time

from sqlalchemy import (
    String, Text, Integer, Boolean, Date, Time, ForeignKey, UniqueConstraint,
)
from sqlalchemy.orm import Mapped, mapped_column

from app.infrastructure.db.base import Base, TimestampMixin, TenantScopedMixin


class Sede(Base, TimestampMixin, TenantScopedMixin):
    __tablename__ = "sedes"

    id: Mapped[int] = mapped_column(primary_key=True)
    codigo: Mapped[str] = mapped_column(String(20), nullable=False)
    nombre: Mapped[str] = mapped_column(String(160), nullable=False)
    direccion: Mapped[str | None] = mapped_column(String(250))
    telefono: Mapped[str | None] = mapped_column(String(20))
    is_active: Mapped[bool] = mapped_column(Boolean, default=True)

    __table_args__ = (UniqueConstraint("tenant_id", "codigo", name="uq_sede_tenant_codigo"),)


class Carrera(Base, TimestampMixin, TenantScopedMixin):
    __tablename__ = "carreras"

    id: Mapped[int] = mapped_column(primary_key=True)
    sede_id: Mapped[int | None] = mapped_column(ForeignKey("sedes.id", ondelete="SET NULL"), index=True)
    codigo: Mapped[str] = mapped_column(String(20), nullable=False)
    nombre: Mapped[str] = mapped_column(String(160), nullable=False)
    nivel: Mapped[str] = mapped_column(String(40), default="Técnica")
    duracion_ciclos: Mapped[int] = mapped_column(Integer, default=6)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True)

    __table_args__ = (UniqueConstraint("tenant_id", "codigo", name="uq_carrera_tenant_codigo"),)


class Especialidad(Base, TimestampMixin, TenantScopedMixin):
    __tablename__ = "especialidades"

    id: Mapped[int] = mapped_column(primary_key=True)
    carrera_id: Mapped[int] = mapped_column(ForeignKey("carreras.id", ondelete="CASCADE"), index=True)
    codigo: Mapped[str] = mapped_column(String(20), nullable=False)
    nombre: Mapped[str] = mapped_column(String(160), nullable=False)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True)

    __table_args__ = (UniqueConstraint("tenant_id", "codigo", name="uq_esp_tenant_codigo"),)


class Programa(Base, TimestampMixin, TenantScopedMixin):
    __tablename__ = "programas"

    id: Mapped[int] = mapped_column(primary_key=True)
    carrera_id: Mapped[int] = mapped_column(ForeignKey("carreras.id", ondelete="CASCADE"), index=True)
    codigo: Mapped[str] = mapped_column(String(20), nullable=False)
    nombre: Mapped[str] = mapped_column(String(160), nullable=False)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True)

    __table_args__ = (UniqueConstraint("tenant_id", "codigo", name="uq_prog_tenant_codigo"),)


class Periodo(Base, TimestampMixin, TenantScopedMixin):
    __tablename__ = "periodos"

    id: Mapped[int] = mapped_column(primary_key=True)
    nombre: Mapped[str] = mapped_column(String(40), nullable=False)
    fecha_inicio: Mapped[date] = mapped_column(Date, nullable=False)
    fecha_fin: Mapped[date] = mapped_column(Date, nullable=False)
    estado: Mapped[str] = mapped_column(String(20), default="activo")
    is_active: Mapped[bool] = mapped_column(Boolean, default=True)

    __table_args__ = (UniqueConstraint("tenant_id", "nombre", name="uq_periodo_tenant_nombre"),)


class Semestre(Base, TimestampMixin, TenantScopedMixin):
    __tablename__ = "semestres"

    id: Mapped[int] = mapped_column(primary_key=True)
    periodo_id: Mapped[int] = mapped_column(ForeignKey("periodos.id", ondelete="CASCADE"), index=True)
    nombre: Mapped[str] = mapped_column(String(20), nullable=False)
    fecha_inicio: Mapped[date] = mapped_column(Date, nullable=False)
    fecha_fin: Mapped[date] = mapped_column(Date, nullable=False)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True)


class Ciclo(Base, TimestampMixin, TenantScopedMixin):
    __tablename__ = "ciclos"

    id: Mapped[int] = mapped_column(primary_key=True)
    numero: Mapped[int] = mapped_column(Integer, nullable=False)
    nombre: Mapped[str] = mapped_column(String(40), nullable=False)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True)

    __table_args__ = (UniqueConstraint("tenant_id", "numero", name="uq_ciclo_tenant_numero"),)


class Aula(Base, TimestampMixin, TenantScopedMixin):
    __tablename__ = "aulas"

    id: Mapped[int] = mapped_column(primary_key=True)
    sede_id: Mapped[int | None] = mapped_column(ForeignKey("sedes.id", ondelete="SET NULL"), index=True)
    nombre: Mapped[str] = mapped_column(String(40), nullable=False)
    capacidad: Mapped[int] = mapped_column(Integer, default=30)
    tipo: Mapped[str] = mapped_column(String(30), default="aula")
    is_active: Mapped[bool] = mapped_column(Boolean, default=True)

    __table_args__ = (UniqueConstraint("tenant_id", "nombre", name="uq_aula_tenant_nombre"),)


class Turno(Base, TimestampMixin, TenantScopedMixin):
    __tablename__ = "turnos"

    id: Mapped[int] = mapped_column(primary_key=True)
    nombre: Mapped[str] = mapped_column(String(40), nullable=False)
    hora_inicio: Mapped[time] = mapped_column(Time, nullable=False)
    hora_fin: Mapped[time] = mapped_column(Time, nullable=False)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True)

    __table_args__ = (UniqueConstraint("tenant_id", "nombre", name="uq_turno_tenant_nombre"),)


class Modalidad(Base, TimestampMixin, TenantScopedMixin):
    __tablename__ = "modalidades"

    id: Mapped[int] = mapped_column(primary_key=True)
    nombre: Mapped[str] = mapped_column(String(40), nullable=False)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True)

    __table_args__ = (UniqueConstraint("tenant_id", "nombre", name="uq_mod_tenant_nombre"),)


class TipoMatricula(Base, TimestampMixin, TenantScopedMixin):
    __tablename__ = "tipos_matricula"

    id: Mapped[int] = mapped_column(primary_key=True)
    nombre: Mapped[str] = mapped_column(String(60), nullable=False)
    descripcion: Mapped[str | None] = mapped_column(String(200))
    is_active: Mapped[bool] = mapped_column(Boolean, default=True)

    __table_args__ = (UniqueConstraint("tenant_id", "nombre", name="uq_tipomat_tenant_nombre"),)


class ParametroGeneral(Base, TimestampMixin, TenantScopedMixin):
    __tablename__ = "parametros_generales"

    id: Mapped[int] = mapped_column(primary_key=True)
    clave: Mapped[str] = mapped_column(String(80), nullable=False)
    valor: Mapped[str | None] = mapped_column(Text)
    descripcion: Mapped[str | None] = mapped_column(String(200))

    __table_args__ = (UniqueConstraint("tenant_id", "clave", name="uq_param_tenant_clave"),)
