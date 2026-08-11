"""Router del módulo Admisión (CRUD genérico, módulo RBAC `admission`)."""
from __future__ import annotations

from app.common.crud import build_crud_router
from app.domains.admission import models, schemas

ROUTERS = [
    build_crud_router(models.Inscripcion, schemas.InscripcionCreate, schemas.InscripcionUpdate, schemas.InscripcionOut, "/inscripciones", "Inscripción", "admission"),
    build_crud_router(models.AdmisionEvaluacion, schemas.AdmisionEvaluacionCreate, schemas.AdmisionEvaluacionUpdate, schemas.AdmisionEvaluacionOut, "/evaluaciones", "Evaluación de admisión", "admission"),
    build_crud_router(models.AdmisionResultado, schemas.AdmisionResultadoCreate, schemas.AdmisionResultadoUpdate, schemas.AdmisionResultadoOut, "/resultados", "Resultado de admisión", "admission"),
    build_crud_router(models.Documento, schemas.DocumentoCreate, schemas.DocumentoUpdate, schemas.DocumentoOut, "/documentos", "Documento", "admission"),
]
