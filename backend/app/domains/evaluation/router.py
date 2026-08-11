"""Router del módulo Evaluaciones (CRUD genérico + cálculos, módulo RBAC `evaluation`)."""
from __future__ import annotations

from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.common.crud import build_crud_router
from app.core.deps import RequirePermission, get_tenant
from app.domains.evaluation import models, schemas
from app.domains.evaluation.service import EvaluationService
from app.infrastructure.db.session import get_db
from app.common.response import ApiResponse

crud_routers = [
    build_crud_router(models.Evaluacion, schemas.EvaluacionCreate, schemas.EvaluacionUpdate, schemas.EvaluacionOut, "/evaluaciones", "Evaluación", "evaluation"),
    build_crud_router(models.Nota, schemas.NotaCreate, schemas.NotaUpdate, schemas.NotaOut, "/notas", "Nota", "evaluation"),
    build_crud_router(models.Acta, schemas.ActaCreate, schemas.ActaUpdate, schemas.ActaOut, "/actas", "Acta", "evaluation"),
]

calc_router = APIRouter(tags=["Evaluación - Cálculos"])


@calc_router.get("/consolidado", response_model=ApiResponse[list[dict]])
def consolidado(
    seccion_id: int = Query(...),
    _: object = Depends(RequirePermission("evaluation:view")),
    db: Session = Depends(get_db),
    _t: int = Depends(get_tenant),
):
    data = EvaluationService(db).consolidado_seccion(seccion_id)
    return ApiResponse(message="Consolidado de notas", data=data)


ROUTERS = crud_routers + [calc_router]
