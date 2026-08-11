"""Base declarativa de SQLAlchemy y utilidades de multi-tenancy.

Decisión de aislamiento: se adopta el patrón "Shared Database, Shared Schema"
con un discriminador `tenant_id` en todas las entidades con datos de
institución, combinado con un filtro global a nivel de repositorio y un
contexto de tenant inyectado por request. Esto garantiza que ninguna consulta
cruze datos entre instituciones.

Para escalar a miles de tenants se documenta la migración a
"Shared Database, Separate Schema" (esquema PostgreSQL por tenant) o RLS.
"""
from __future__ import annotations

from contextvars import ContextVar
from datetime import datetime

from sqlalchemy import DateTime, Integer, ForeignKey, func
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column

# Contexto del tenant actual para la request en curso.
current_tenant_id: ContextVar[int | None] = ContextVar("current_tenant_id", default=None)


class Base(DeclarativeBase):
    pass


class TimestampMixin:
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), nullable=False
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        onupdate=func.now(),
        nullable=False,
    )


class TenantScopedMixin:
    """Toda entidad con datos de una institución hereda esto.

    El repositorio filtra siempre por `tenant_id` usando el contexto actual,
    imposibilitando la contaminación de datos entre tenants.
    """

    tenant_id: Mapped[int] = mapped_column(
        ForeignKey("tenants.id", ondelete="CASCADE"), nullable=False, index=True
    )
