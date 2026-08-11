"""Modelos del módulo Biblioteca.

Gestión de acervo (libros + inventario físico), préstamos y multas.
"""
from __future__ import annotations

from datetime import date

from sqlalchemy import (
    String, Text, Integer, Boolean, Date, Float, ForeignKey, UniqueConstraint,
)
from sqlalchemy.orm import Mapped, mapped_column

from app.infrastructure.db.base import Base, TimestampMixin, TenantScopedMixin


class Libro(Base, TimestampMixin, TenantScopedMixin):
    __tablename__ = "libros"

    id: Mapped[int] = mapped_column(primary_key=True)
    titulo: Mapped[str] = mapped_column(String(200), nullable=False)
    autor: Mapped[str | None] = mapped_column(String(160))
    isbn: Mapped[str | None] = mapped_column(String(20))
    editorial: Mapped[str | None] = mapped_column(String(120))
    ano: Mapped[int | None] = mapped_column(Integer)
    ejemplares: Mapped[int] = mapped_column(Integer, default=1)
    disponibles: Mapped[int] = mapped_column(Integer, default=1)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True)


class Inventario(Base, TimestampMixin, TenantScopedMixin):
    __tablename__ = "inventario_biblioteca"

    id: Mapped[int] = mapped_column(primary_key=True)
    libro_id: Mapped[int] = mapped_column(ForeignKey("libros.id", ondelete="CASCADE"), index=True)
    codigo_inventario: Mapped[str] = mapped_column(String(40), nullable=False)
    ubicacion: Mapped[str | None] = mapped_column(String(60))
    estado: Mapped[str] = mapped_column(String(20), default="disponible")

    __table_args__ = (UniqueConstraint("tenant_id", "codigo_inventario", name="uq_inv_tenant_codigo"),)


class Prestamo(Base, TimestampMixin, TenantScopedMixin):
    __tablename__ = "prestamos"

    id: Mapped[int] = mapped_column(primary_key=True)
    libro_id: Mapped[int] = mapped_column(ForeignKey("libros.id", ondelete="CASCADE"), index=True)
    estudiante_id: Mapped[int | None] = mapped_column(ForeignKey("estudiantes.id", ondelete="SET NULL"), index=True)
    fecha_prestamo: Mapped[date] = mapped_column(Date, nullable=False)
    fecha_devolucion: Mapped[date | None] = mapped_column(Date)
    fecha_devuelto: Mapped[date | None] = mapped_column(Date)
    estado: Mapped[str] = mapped_column(String(20), default="prestado")


class Multa(Base, TimestampMixin, TenantScopedMixin):
    __tablename__ = "multas"

    id: Mapped[int] = mapped_column(primary_key=True)
    prestamo_id: Mapped[int] = mapped_column(ForeignKey("prestamos.id", ondelete="CASCADE"), index=True)
    monto: Mapped[float] = mapped_column(Float, default=0)
    pagado: Mapped[bool] = mapped_column(Boolean, default=False)
    fecha: Mapped[date] = mapped_column(Date, nullable=False)
