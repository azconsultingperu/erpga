"""Router del módulo Configuración.

Reutiliza el builder CRUD genérico de `common.crud` para las 12 entidades
tenant-scoped, aplicando permisos RBAC (`config:view/create/edit/delete`).
"""
from __future__ import annotations

from app.common.crud import build_crud_router
from app.domains.config import models, schemas

ROUTERS = [
    build_crud_router(models.Sede, schemas.SedeCreate, schemas.SedeUpdate, schemas.SedeOut, "/sedes", "Sede", "config"),
    build_crud_router(models.Carrera, schemas.CarreraCreate, schemas.CarreraUpdate, schemas.CarreraOut, "/carreras", "Carrera", "config"),
    build_crud_router(models.Especialidad, schemas.EspecialidadCreate, schemas.EspecialidadUpdate, schemas.EspecialidadOut, "/especialidades", "Especialidad", "config"),
    build_crud_router(models.Programa, schemas.ProgramaCreate, schemas.ProgramaUpdate, schemas.ProgramaOut, "/programas", "Programa", "config"),
    build_crud_router(models.Periodo, schemas.PeriodoCreate, schemas.PeriodoUpdate, schemas.PeriodoOut, "/periodos", "Periodo", "config"),
    build_crud_router(models.Semestre, schemas.SemestreCreate, schemas.SemestreUpdate, schemas.SemestreOut, "/semestres", "Semestre", "config"),
    build_crud_router(models.Ciclo, schemas.CicloCreate, schemas.CicloUpdate, schemas.CicloOut, "/ciclos", "Ciclo", "config"),
    build_crud_router(models.Aula, schemas.AulaCreate, schemas.AulaUpdate, schemas.AulaOut, "/aulas", "Aula", "config"),
    build_crud_router(models.Turno, schemas.TurnoCreate, schemas.TurnoUpdate, schemas.TurnoOut, "/turnos", "Turno", "config"),
    build_crud_router(models.Modalidad, schemas.ModalidadCreate, schemas.ModalidadUpdate, schemas.ModalidadOut, "/modalidades", "Modalidad", "config"),
    build_crud_router(models.TipoMatricula, schemas.TipoMatriculaCreate, schemas.TipoMatriculaUpdate, schemas.TipoMatriculaOut, "/tipos-matricula", "Tipo de matrícula", "config"),
    build_crud_router(models.ParametroGeneral, schemas.ParametroGeneralCreate, schemas.ParametroGeneralUpdate, schemas.ParametroGeneralOut, "/parametros", "Parámetro general", "config"),
]
