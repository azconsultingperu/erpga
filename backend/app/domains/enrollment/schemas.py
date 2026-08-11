"""Esquemas Pydantic del módulo Matrículas."""
from __future__ import annotations

from datetime import date
from typing import Optional

from pydantic import BaseModel, ConfigDict, Field


def _out() -> ConfigDict:
    return ConfigDict(from_attributes=True)


class MatriculaCreate(BaseModel):
    estudiante_id: int
    carrera_id: int
    periodo_id: Optional[int] = None
    ciclo_id: Optional[int] = None
    turno_id: Optional[int] = None
    modalidad_id: Optional[int] = None
    tipo_matricula_id: Optional[int] = None
    fecha: date
    monto: float = 0
    estado: str = "nueva"
    contrato_url: Optional[str] = None
    observacion: Optional[str] = None


class MatriculaUpdate(BaseModel):
    estudiante_id: Optional[int] = None
    carrera_id: Optional[int] = None
    periodo_id: Optional[int] = None
    ciclo_id: Optional[int] = None
    turno_id: Optional[int] = None
    modalidad_id: Optional[int] = None
    tipo_matricula_id: Optional[int] = None
    fecha: Optional[date] = None
    monto: Optional[float] = None
    estado: Optional[str] = None
    contrato_url: Optional[str] = None
    observacion: Optional[str] = None


class MatriculaOut(BaseModel):
    model_config = _out()
    id: int
    tenant_id: int
    estudiante_id: int
    carrera_id: int
    periodo_id: Optional[int]
    ciclo_id: Optional[int]
    turno_id: Optional[int]
    modalidad_id: Optional[int]
    tipo_matricula_id: Optional[int]
    fecha: date
    monto: float
    estado: str
    codigo_qr: str
    contrato_url: Optional[str]
    observacion: Optional[str]


class CargaAcademicaCreate(BaseModel):
    matricula_id: int
    asignatura: str = Field(max_length=160)
    docente_id: Optional[int] = None
    ciclo_id: Optional[int] = None


class CargaAcademicaUpdate(BaseModel):
    matricula_id: Optional[int] = None
    asignatura: Optional[str] = None
    docente_id: Optional[int] = None
    ciclo_id: Optional[int] = None


class CargaAcademicaOut(BaseModel):
    model_config = _out()
    id: int
    tenant_id: int
    matricula_id: int
    asignatura: str
    docente_id: Optional[int]
    ciclo_id: Optional[int]
