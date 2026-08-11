"""Esquemas Pydantic del módulo Académico."""
from __future__ import annotations

from datetime import time
from typing import Optional

from pydantic import BaseModel, ConfigDict, Field


def _out() -> ConfigDict:
    return ConfigDict(from_attributes=True)


class CursoCreate(BaseModel):
    codigo: str = Field(max_length=20)
    nombre: str = Field(max_length=160)
    carrera_id: Optional[int] = None
    ciclo_id: Optional[int] = None
    creditos: int = 3
    horas_teoria: int = 0
    horas_practica: int = 0
    tipo: str = "obligatorio"
    is_active: bool = True


class CursoUpdate(BaseModel):
    codigo: Optional[str] = None
    nombre: Optional[str] = None
    carrera_id: Optional[int] = None
    ciclo_id: Optional[int] = None
    creditos: Optional[int] = None
    horas_teoria: Optional[int] = None
    horas_practica: Optional[int] = None
    tipo: Optional[str] = None
    is_active: Optional[bool] = None


class CursoOut(BaseModel):
    model_config = _out()
    id: int
    tenant_id: int
    codigo: str
    nombre: str
    carrera_id: Optional[int]
    ciclo_id: Optional[int]
    creditos: int
    horas_teoria: int
    horas_practica: int
    tipo: str
    is_active: bool


class MallaCreate(BaseModel):
    carrera_id: Optional[int] = None
    nombre: str = Field(max_length=160)
    is_active: bool = True


class MallaUpdate(BaseModel):
    carrera_id: Optional[int] = None
    nombre: Optional[str] = None
    is_active: Optional[bool] = None


class MallaOut(BaseModel):
    model_config = _out()
    id: int
    tenant_id: int
    carrera_id: Optional[int]
    nombre: str
    is_active: bool


class MallaDetalleCreate(BaseModel):
    malla_id: int
    curso_id: Optional[int] = None
    ciclo_id: Optional[int] = None
    tipo: str = "obligatorio"


class MallaDetalleUpdate(BaseModel):
    malla_id: Optional[int] = None
    curso_id: Optional[int] = None
    ciclo_id: Optional[int] = None
    tipo: Optional[str] = None


class MallaDetalleOut(BaseModel):
    model_config = _out()
    id: int
    tenant_id: int
    malla_id: int
    curso_id: Optional[int]
    ciclo_id: Optional[int]
    tipo: str


class CompetenciaCreate(BaseModel):
    nombre: str = Field(max_length=160)
    descripcion: Optional[str] = None
    curso_id: Optional[int] = None
    is_active: bool = True


class CompetenciaUpdate(BaseModel):
    nombre: Optional[str] = None
    descripcion: Optional[str] = None
    curso_id: Optional[int] = None
    is_active: Optional[bool] = None


class CompetenciaOut(BaseModel):
    model_config = _out()
    id: int
    tenant_id: int
    nombre: str
    descripcion: Optional[str]
    curso_id: Optional[int]
    is_active: bool


class ResultadoAprendizajeCreate(BaseModel):
    competencia_id: int
    descripcion: str


class ResultadoAprendizajeUpdate(BaseModel):
    competencia_id: Optional[int] = None
    descripcion: Optional[str] = None


class ResultadoAprendizajeOut(BaseModel):
    model_config = _out()
    id: int
    tenant_id: int
    competencia_id: int
    descripcion: str


class SeccionCreate(BaseModel):
    curso_id: Optional[int] = None
    nombre: str = Field(max_length=20)
    docente_id: Optional[int] = None
    turno_id: Optional[int] = None
    capacidad: int = 30
    is_active: bool = True


class SeccionUpdate(BaseModel):
    curso_id: Optional[int] = None
    nombre: Optional[str] = None
    docente_id: Optional[int] = None
    turno_id: Optional[int] = None
    capacidad: Optional[int] = None
    is_active: Optional[bool] = None


class SeccionOut(BaseModel):
    model_config = _out()
    id: int
    tenant_id: int
    curso_id: Optional[int]
    nombre: str
    docente_id: Optional[int]
    turno_id: Optional[int]
    capacidad: int
    is_active: bool


class HorarioCreate(BaseModel):
    seccion_id: int
    dia: int = Field(ge=1, le=7)
    hora_inicio: time
    hora_fin: time
    aula_id: Optional[int] = None


class HorarioUpdate(BaseModel):
    seccion_id: Optional[int] = None
    dia: Optional[int] = None
    hora_inicio: Optional[time] = None
    hora_fin: Optional[time] = None
    aula_id: Optional[int] = None


class HorarioOut(BaseModel):
    model_config = _out()
    id: int
    tenant_id: int
    seccion_id: int
    dia: int
    hora_inicio: time
    hora_fin: time
    aula_id: Optional[int]
