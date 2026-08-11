"""Router del módulo Personas (reutiliza CRUD genérico, módulo RBAC `people`)."""
from __future__ import annotations

from app.common.crud import build_crud_router
from app.domains.people import models, schemas

ROUTERS = [
    build_crud_router(models.Persona, schemas.PersonaCreate, schemas.PersonaUpdate, schemas.PersonaOut, "/personas", "Persona", "people"),
    build_crud_router(models.Estudiante, schemas.EstudianteCreate, schemas.EstudianteUpdate, schemas.EstudianteOut, "/estudiantes", "Estudiante", "people"),
    build_crud_router(models.Docente, schemas.DocenteCreate, schemas.DocenteUpdate, schemas.DocenteOut, "/docentes", "Docente", "people"),
    build_crud_router(models.Administrativo, schemas.AdministrativoCreate, schemas.AdministrativoUpdate, schemas.AdministrativoOut, "/administrativos", "Administrativo", "people"),
    build_crud_router(models.Padre, schemas.PadreCreate, schemas.PadreUpdate, schemas.PadreOut, "/padres", "Padre/Apoderado", "people"),
    build_crud_router(models.Egresado, schemas.EgresadoCreate, schemas.EgresadoUpdate, schemas.EgresadoOut, "/egresados", "Egresado", "people"),
]
