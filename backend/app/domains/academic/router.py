"""Router del módulo Académico (CRUD genérico, módulo RBAC `academic`)."""
from __future__ import annotations

from app.common.crud import build_crud_router
from app.domains.academic import models, schemas

ROUTERS = [
    build_crud_router(models.Curso, schemas.CursoCreate, schemas.CursoUpdate, schemas.CursoOut, "/cursos", "Curso", "academic"),
    build_crud_router(models.Malla, schemas.MallaCreate, schemas.MallaUpdate, schemas.MallaOut, "/mallas", "Malla curricular", "academic"),
    build_crud_router(models.MallaDetalle, schemas.MallaDetalleCreate, schemas.MallaDetalleUpdate, schemas.MallaDetalleOut, "/malla-detalle", "Detalle de malla", "academic"),
    build_crud_router(models.Competencia, schemas.CompetenciaCreate, schemas.CompetenciaUpdate, schemas.CompetenciaOut, "/competencias", "Competencia", "academic"),
    build_crud_router(models.ResultadoAprendizaje, schemas.ResultadoAprendizajeCreate, schemas.ResultadoAprendizajeUpdate, schemas.ResultadoAprendizajeOut, "/resultados-aprendizaje", "Resultado de aprendizaje", "academic"),
    build_crud_router(models.Seccion, schemas.SeccionCreate, schemas.SeccionUpdate, schemas.SeccionOut, "/secciones", "Sección", "academic"),
    build_crud_router(models.Horario, schemas.HorarioCreate, schemas.HorarioUpdate, schemas.HorarioOut, "/horarios", "Horario", "academic"),
]
