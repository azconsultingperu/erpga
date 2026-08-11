"""Router del módulo Matrículas (CRUD genérico, módulo RBAC `enrollment`)."""
from __future__ import annotations

from app.common.crud import build_crud_router
from app.domains.enrollment import models, schemas

ROUTERS = [
    build_crud_router(models.Matricula, schemas.MatriculaCreate, schemas.MatriculaUpdate, schemas.MatriculaOut, "/matriculas", "Matrícula", "enrollment"),
    build_crud_router(models.CargaAcademica, schemas.CargaAcademicaCreate, schemas.CargaAcademicaUpdate, schemas.CargaAcademicaOut, "/carga-academica", "Carga académica", "enrollment"),
]
