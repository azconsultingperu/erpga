"""Builder CRUD genérico reutilizable (patrón Repository + DRY).

Genera los endpoints listar / crear / obtener / actualizar / eliminar / exportar
para cualquier entidad tenant-scoped, aplicando permisos RBAC y aislamiento de
datos. Lo comparten todos los módulos del sistema.
"""
from __future__ import annotations

import csv
import io
import json
from datetime import date, datetime
from decimal import Decimal

from fastapi import APIRouter, Body, Depends, Query, Request
from fastapi.responses import Response
from sqlalchemy import String, select
from sqlalchemy.orm import Session

from app.core.deps import RequirePermission, get_tenant, get_current_user
from app.core.exceptions import NotFoundError
from app.common.repository import BaseRepository
from app.common.response import ApiResponse
from app.domains.users.models import User
from app.infrastructure.db.session import get_db


def _to_row(model, obj) -> dict:
    row = {}
    for col in model.__table__.columns:
        v = getattr(obj, col.name)
        if v is None:
            row[col.name] = None
        elif isinstance(v, (datetime, date)):
            row[col.name] = v.isoformat()
        elif isinstance(v, Decimal):
            row[col.name] = float(v)
        else:
            row[col.name] = v
    return row


def _audit(db: Session, user: User, request: Request, action: str, entity: str, entity_id: int | None = None, metadata: dict | None = None) -> None:
    """Escribe un registro de auditoría sin abortar la operación principal."""
    try:
        from app.domains.audit.service import AuditService

        AuditService(db).log(
            user_id=user.id,
            action=action,
            entity=entity,
            entity_id=entity_id,
            ip_address=request.client.host if request.client else None,
            user_agent=request.headers.get("user-agent"),
            metadata=metadata,
        )
    except Exception:
        db.rollback()


def build_crud_router(model, create_schema, update_schema, out_schema, prefix: str, label: str, module: str = "config"):
    router = APIRouter(prefix=prefix, tags=[label])
    Repo = type(f"{model.__name__}Repo", (BaseRepository,), {"model": model})

    @router.get("", response_model=ApiResponse[list[out_schema]])
    def list_items(
        q: str | None = Query(None, description="Buscar en campos de texto"),
        sort: str | None = Query(None, description="Columna para ordenar"),
        order: str = Query("asc", pattern="^(asc|desc)$"),
        page: int | None = Query(None, ge=1, description="Página (1-based)"),
        page_size: int | None = Query(None, ge=1, le=200, description="Tamaño de página"),
        _: object = Depends(RequirePermission(f"{module}:view")),
        db: Session = Depends(get_db),
        _t: int = Depends(get_tenant),
    ):
        items = Repo(db).list_all()
        if q:
            needle = q.lower()
            text_cols = [c.name for c in model.__table__.columns
                         if isinstance(c.type, String)]
            items = [
                i for i in items
                if any(needle in str(getattr(i, c) or "").lower() for c in text_cols)
            ]
        if sort and sort in {c.name for c in model.__table__.columns}:
            def _key(i):
                v = getattr(i, sort)
                return (v is None, v if v is not None else "")
            items = sorted(items, key=_key, reverse=(order == "desc"))

        meta = None
        if page is not None and page_size is not None:
            total = len(items)
            pages = (total + page_size - 1) // page_size if page_size else 1
            start = (page - 1) * page_size
            items = items[start:start + page_size]
            meta = {"total": total, "page": page, "page_size": page_size, "pages": pages}

        return ApiResponse(
            message=f"{label} listados",
            data=[out_schema.model_validate(i) for i in items],
            meta=meta,
        )

    @router.post("", response_model=ApiResponse[out_schema], status_code=201)
    def create_item(
        request: Request,
        payload: dict = Body(...),
        _: object = Depends(RequirePermission(f"{module}:create")),
        user: User = Depends(get_current_user),
        db: Session = Depends(get_db),
        _t: int = Depends(get_tenant),
    ):
        repo = Repo(db)
        obj = model(**create_schema(**payload).model_dump())
        repo.add(obj)
        repo.commit()
        repo.refresh(obj)
        _audit(db, user, request, f"{module}.create", label, getattr(obj, "id", None),
               {"campos": sorted(create_schema(**payload).model_dump().keys())})
        return ApiResponse(message=f"{label} creado", data=out_schema.model_validate(obj))

    @router.get("/export")
    def export_items(
        format: str = Query("csv", pattern="^(csv|json)$"),
        _: object = Depends(RequirePermission(f"{module}:export")),
        db: Session = Depends(get_db),
        _t: int = Depends(get_tenant),
    ):
        items = Repo(db).list_all()
        data = [_to_row(model, i) for i in items]
        if format == "json":
            return Response(
                content=json.dumps(data, default=str, ensure_ascii=False),
                media_type="application/json",
                headers={"Content-Disposition": f"attachment; filename={label}.json"},
            )
        si = io.StringIO()
        cols = [c.name for c in model.__table__.columns]
        writer = csv.DictWriter(si, fieldnames=cols)
        writer.writeheader()
        for row in data:
            writer.writerow({k: ("" if v is None else v) for k, v in row.items()})
        return Response(
            content=si.getvalue(),
            media_type="text/csv",
            headers={"Content-Disposition": f"attachment; filename={label}.csv"},
        )

    @router.get("/{item_id}", response_model=ApiResponse[out_schema])
    def get_item(
        item_id: int,
        _: object = Depends(RequirePermission(f"{module}:view")),
        db: Session = Depends(get_db),
        _t: int = Depends(get_tenant),
    ):
        obj = Repo(db).get(item_id)
        if not obj:
            raise NotFoundError(f"{label} no encontrado")
        return ApiResponse(message=label, data=out_schema.model_validate(obj))

    @router.put("/{item_id}", response_model=ApiResponse[out_schema])
    def update_item(
        item_id: int,
        request: Request,
        payload: dict = Body(...),
        _: object = Depends(RequirePermission(f"{module}:edit")),
        user: User = Depends(get_current_user),
        db: Session = Depends(get_db),
        _t: int = Depends(get_tenant),
    ):
        repo = Repo(db)
        obj = repo.get(item_id)
        if not obj:
            raise NotFoundError(f"{label} no encontrado")
        changes = update_schema(**payload).model_dump(exclude_unset=True)
        for field, value in changes.items():
            setattr(obj, field, value)
        repo.commit()
        repo.refresh(obj)
        _audit(db, user, request, f"{module}.update", label, item_id, {"campos": sorted(changes.keys())})
        return ApiResponse(message=f"{label} actualizado", data=out_schema.model_validate(obj))

    @router.delete("/{item_id}", response_model=ApiResponse[None])
    def delete_item(
        item_id: int,
        request: Request,
        _: object = Depends(RequirePermission(f"{module}:delete")),
        user: User = Depends(get_current_user),
        db: Session = Depends(get_db),
        _t: int = Depends(get_tenant),
    ):
        repo = Repo(db)
        obj = repo.get(item_id)
        if not obj:
            raise NotFoundError(f"{label} no encontrado")
        repo.delete(obj)
        repo.commit()
        _audit(db, user, request, f"{module}.delete", label, item_id)
        return ApiResponse(message=f"{label} eliminado")

    return router
