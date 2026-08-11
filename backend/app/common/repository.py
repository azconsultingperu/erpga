"""Repositorio genérico (Repository Pattern).

Garantiza el aislamiento multi-tenant: todas las lecturas de entidades
`TenantScopedMixin` se filtran automáticamente por el `tenant_id` del contexto
actual (`current_tenant_id`). Esto imposibilita la fuga de datos entre
instituciones a nivel de capa de persistencia.
"""
from __future__ import annotations

from typing import Any, List, Optional, Type, TypeVar

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.infrastructure.db.base import Base, TenantScopedMixin, current_tenant_id

M = TypeVar("M", bound=Base)


class BaseRepository:
    model: Type[M]

    def __init__(self, db: Session):
        self.db = db

    def _tenant_filter(self, stmt):
        if isinstance(self.model, type) and issubclass(self.model, TenantScopedMixin):
            tid = current_tenant_id.get()
            if tid is None:
                raise RuntimeError("Tenant context no inicializado para entidad scoped")
            return stmt.where(self.model.tenant_id == tid)
        return stmt

    def get(self, entity_id: int) -> Optional[M]:
        stmt = select(self.model).where(self.model.id == entity_id)
        stmt = self._tenant_filter(stmt)
        return self.db.execute(stmt).scalar_one_or_none()

    def list_all(self) -> List[M]:
        stmt = select(self.model)
        stmt = self._tenant_filter(stmt)
        return list(self.db.execute(stmt).scalars().all())

    def add(self, entity: M) -> M:
        if isinstance(entity, TenantScopedMixin):
            tid = current_tenant_id.get()
            if tid is not None:
                entity.tenant_id = tid
        self.db.add(entity)
        self.db.flush()
        return entity

    def delete(self, entity: M) -> None:
        self.db.delete(entity)

    def commit(self) -> None:
        self.db.commit()

    def refresh(self, entity: M) -> M:
        self.db.refresh(entity)
        return entity
