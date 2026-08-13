"""Servicio de Auditoría: consulta con filtros, paginación y exportación.

El log se escribe vía `AuditRepository.log` desde los servicios/dominios que
registran acciones críticas (auth, CRUD, seguridad). Aquí se resuelve la
lectura para la vista de Seguridad: filtros por usuario/entidad/acción/fechas,
paginación y exportación CSV/JSON.
"""
from __future__ import annotations

import csv
import io
import json
from datetime import date, datetime
from typing import Any

from sqlalchemy import or_, select
from sqlalchemy.orm import Session

from app.domains.audit.models import AuditLog
from app.domains.audit.repository import AuditRepository
from app.infrastructure.db.base import current_tenant_id


def _row(log: AuditLog) -> dict[str, Any]:
    meta = {}
    if log.metadata_json:
        try:
            meta = json.loads(log.metadata_json)
        except Exception:
            meta = {}
    return {
        "id": log.id,
        "user_id": log.user_id,
        "action": log.action,
        "entity": log.entity,
        "entity_id": log.entity_id,
        "ip_address": log.ip_address,
        "user_agent": log.user_agent,
        "metadata": meta,
        "created_at": log.created_at.isoformat() if log.created_at else None,
    }


class AuditService:
    def __init__(self, db: Session):
        self.db = db
        self.repo = AuditRepository(db)

    def log(
        self,
        *,
        user_id: int | None,
        action: str,
        entity: str | None = None,
        entity_id: int | None = None,
        ip_address: str | None = None,
        user_agent: str | None = None,
        metadata: dict | None = None,
    ) -> AuditLog:
        """Escribe un registro de auditoría (tenant-scoped)."""
        entry = self.repo.log(
            user_id=user_id,
            action=action,
            entity=entity,
            entity_id=entity_id,
            ip_address=ip_address,
            user_agent=user_agent,
            metadata_json=json.dumps(metadata, ensure_ascii=False) if metadata else None,
        )
        self.db.commit()
        self.db.refresh(entry)
        return entry

    def query(
        self,
        *,
        q: str | None = None,
        user_id: int | None = None,
        action: str | None = None,
        entity: str | None = None,
        fecha_desde: date | None = None,
        fecha_hasta: date | None = None,
        sort: str | None = None,
        order: str = "desc",
        page: int | None = None,
        page_size: int | None = None,
    ) -> dict:
        """Consulta el log con filtros y paginación. Devuelve data + meta."""
        tid = current_tenant_id.get()
        stmt = select(AuditLog).where(AuditLog.tenant_id == tid)

        if q:
            needle = f"%{q.lower()}%"
            stmt = stmt.where(
                or_(
                    AuditLog.action.ilike(needle),
                    AuditLog.entity.ilike(needle),
                    AuditLog.user_agent.ilike(needle),
                )
            )
        if user_id is not None:
            stmt = stmt.where(AuditLog.user_id == user_id)
        if action:
            stmt = stmt.where(AuditLog.action == action)
        if entity:
            stmt = stmt.where(AuditLog.entity == entity)
        if fecha_desde:
            stmt = stmt.where(AuditLog.created_at >= datetime.combine(fecha_desde, datetime.min.time()))
        if fecha_hasta:
            stmt = stmt.where(AuditLog.created_at <= datetime.combine(fecha_hasta, datetime.max.time()))

        sort_col = {"action", "entity", "user_id", "created_at"}.intersection({sort}).pop() if sort else "created_at"
        stmt = stmt.order_by(
            getattr(AuditLog, sort_col).desc() if order == "desc" else getattr(AuditLog, sort_col).asc()
        )

        rows = list(self.db.execute(stmt).scalars().all())

        meta = None
        if page is not None and page_size is not None:
            total = len(rows)
            pages = (total + page_size - 1) // page_size if page_size else 1
            start = (page - 1) * page_size
            rows = rows[start:start + page_size]
            meta = {"total": total, "page": page, "page_size": page_size, "pages": pages}

        return {"data": [_row(r) for r in rows], "meta": meta}

    def export(self, format: str = "csv", **filters) -> tuple[str, str, str]:
        """Exporta el log (con los filtros indicados) a CSV o JSON.

        Devuelve (contenido, media_type, filename).
        """
        result = self.query(page=None, **filters)
        rows = result["data"]
        cols = ["id", "created_at", "user_id", "action", "entity", "entity_id",
                "ip_address", "user_agent", "metadata"]

        if format == "json":
            content = json.dumps(rows, ensure_ascii=False, default=str)
            return content, "application/json", "auditoria.json"

        si = io.StringIO()
        writer = csv.DictWriter(si, fieldnames=cols)
        writer.writeheader()
        for row in rows:
            writer.writerow({
                "id": row["id"], "created_at": row["created_at"], "user_id": row["user_id"],
                "action": row["action"], "entity": row["entity"], "entity_id": row["entity_id"],
                "ip_address": row["ip_address"], "user_agent": row["user_agent"],
                "metadata": json.dumps(row["metadata"], ensure_ascii=False, default=str),
            })
        return si.getvalue(), "text/csv", "auditoria.csv"
