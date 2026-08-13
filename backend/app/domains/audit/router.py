"""Router de Auditoría: consulta del log con filtros y exportación.

Lectura restringida a permisos de seguridad (security:view / security:export).
El registro del log ocurre desde los servicios de cada dominio.
"""
from __future__ import annotations

from datetime import date

from fastapi import APIRouter, Depends, Query
from fastapi.responses import Response

from app.core.deps import RequirePermission, get_tenant
from app.domains.audit.service import AuditService
from app.infrastructure.db.session import get_db
from app.common.response import ApiResponse

router = APIRouter(prefix="/audit", tags=["Auditoría"])


@router.get("", response_model=ApiResponse[list[dict]])
def list_audit(
    q: str | None = Query(None, description="Buscar en acción/entidad/user-agent"),
    user_id: int | None = Query(None, description="Filtrar por usuario (id)"),
    action: str | None = Query(None, description="Filtrar por acción exacta"),
    entity: str | None = Query(None, description="Filtrar por entidad"),
    fecha_desde: date | None = Query(None, description="Inicio del rango (YYYY-MM-DD)"),
    fecha_hasta: date | None = Query(None, description="Fin del rango (YYYY-MM-DD)"),
    sort: str | None = Query(None, description="Columna para ordenar"),
    order: str = Query("desc", pattern="^(asc|desc)$"),
    page: int | None = Query(None, ge=1, description="Página (1-based)"),
    page_size: int | None = Query(None, ge=1, le=200, description="Tamaño de página"),
    _: object = Depends(RequirePermission("security:view")),
    _t: int = Depends(get_tenant),
    db=Depends(get_db),
):
    result = AuditService(db).query(
        q=q,
        user_id=user_id,
        action=action,
        entity=entity,
        fecha_desde=fecha_desde,
        fecha_hasta=fecha_hasta,
        sort=sort,
        order=order,
        page=page,
        page_size=page_size,
    )
    return ApiResponse(message="Registros de auditoría", data=result["data"], meta=result["meta"])


@router.get("/export")
def export_audit(
    format: str = Query("csv", pattern="^(csv|json)$"),
    q: str | None = None,
    user_id: int | None = Query(None),
    action: str | None = None,
    entity: str | None = None,
    fecha_desde: date | None = None,
    fecha_hasta: date | None = None,
    _: object = Depends(RequirePermission("security:export")),
    _t: int = Depends(get_tenant),
    db=Depends(get_db),
):
    content, media_type, filename = AuditService(db).export(
        format=format,
        q=q,
        user_id=user_id,
        action=action,
        entity=entity,
        fecha_desde=fecha_desde,
        fecha_hasta=fecha_hasta,
    )
    return Response(
        content=content,
        media_type=media_type,
        headers={"Content-Disposition": f"attachment; filename={filename}"},
    )
