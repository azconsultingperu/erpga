"""Router del módulo Reportes (CRUD genérico + indicadores, módulo RBAC `reports`)."""
from __future__ import annotations

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.common.crud import build_crud_router
from app.core.deps import RequirePermission, get_tenant
from app.domains.reports import models, schemas
from app.domains.reports.service import ReportsService
from app.infrastructure.db.session import get_db
from app.common.response import ApiResponse

crud_routers = [
    build_crud_router(models.Reporte, schemas.ReporteCreate, schemas.ReporteUpdate, schemas.ReporteOut, "/reportes", "Reporte", "reports"),
    build_crud_router(models.Indicador, schemas.IndicadorCreate, schemas.IndicadorUpdate, schemas.IndicadorOut, "/indicadores", "Indicador", "reports"),
]

calc_router = APIRouter(tags=["Reportes - Indicadores"])


@calc_router.get("/kpi", response_model=ApiResponse[dict])
def indicadores(
    _: object = Depends(RequirePermission("reports:view")),
    db: Session = Depends(get_db),
    tenant_id: int = Depends(get_tenant),
):
    data = ReportsService(db).indicadores(tenant_id)
    return ApiResponse(message="Indicadores del tenant", data=data)


@calc_router.get("/dashboard", response_model=ApiResponse[dict])
def dashboard(
    _: object = Depends(RequirePermission("reports:view")),
    db: Session = Depends(get_db),
    tenant_id: int = Depends(get_tenant),
):
    data = ReportsService(db).dashboard(tenant_id)
    return ApiResponse(message="Datos del panel", data=data)


ROUTERS = crud_routers + [calc_router]
