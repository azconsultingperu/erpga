"""Modelos del módulo Reportes.

Persiste definiciones de reportes y KPIs/indicadores configurables por
institución. El cálculo real (dashboard, Excel/PDF, gráficos) se sirve desde
los agregados de los demás módulos.
"""
from __future__ import annotations

from sqlalchemy import String, Text, Float, ForeignKey
from sqlalchemy.orm import Mapped, mapped_column

from app.infrastructure.db.base import Base, TimestampMixin, TenantScopedMixin


class Reporte(Base, TimestampMixin, TenantScopedMixin):
    __tablename__ = "reportes"

    id: Mapped[int] = mapped_column(primary_key=True)
    nombre: Mapped[str] = mapped_column(String(160), nullable=False)
    modulo: Mapped[str] = mapped_column(String(40), nullable=False)
    parametros_json: Mapped[str | None] = mapped_column(Text)
    creado_por: Mapped[int | None] = mapped_column(ForeignKey("users.id", ondelete="SET NULL"), index=True)
    is_public: Mapped[bool] = mapped_column(default=False)


class Indicador(Base, TimestampMixin, TenantScopedMixin):
    __tablename__ = "indicadores"

    id: Mapped[int] = mapped_column(primary_key=True)
    nombre: Mapped[str] = mapped_column(String(160), nullable=False)
    modulo: Mapped[str] = mapped_column(String(40), nullable=False)
    formula: Mapped[str | None] = mapped_column(Text)
    unidad: Mapped[str | None] = mapped_column(String(20))
    meta: Mapped[float] = mapped_column(Float, default=0)
