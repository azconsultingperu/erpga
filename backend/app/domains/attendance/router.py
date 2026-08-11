"""Router del módulo Asistencia (CRUD genérico, módulo RBAC `attendance`)."""
from __future__ import annotations

from app.common.crud import build_crud_router
from app.domains.attendance import models, schemas

ROUTERS = [
    build_crud_router(models.AsistenciaEstudiante, schemas.AsistenciaEstudianteCreate, schemas.AsistenciaEstudianteUpdate, schemas.AsistenciaEstudianteOut, "/estudiantes", "Asistencia estudiante", "attendance"),
    build_crud_router(models.AsistenciaDocente, schemas.AsistenciaDocenteCreate, schemas.AsistenciaDocenteUpdate, schemas.AsistenciaDocenteOut, "/docentes", "Asistencia docente", "attendance"),
    build_crud_router(models.Justificacion, schemas.JustificacionCreate, schemas.JustificacionUpdate, schemas.JustificacionOut, "/justificaciones", "Justificación", "attendance"),
]
