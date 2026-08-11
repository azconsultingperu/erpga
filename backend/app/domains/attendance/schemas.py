"""Esquemas Pydantic del módulo Asistencia."""
from __future__ import annotations

from datetime import date, time
from typing import Optional

from pydantic import BaseModel, ConfigDict, Field


def _out() -> ConfigDict:
    return ConfigDict(from_attributes=True)


class AsistenciaEstudianteCreate(BaseModel):
    estudiante_id: int
    seccion_id: Optional[int] = None
    fecha: date
    estado: str = "presente"


class AsistenciaEstudianteUpdate(BaseModel):
    estudiante_id: Optional[int] = None
    seccion_id: Optional[int] = None
    fecha: Optional[date] = None
    estado: Optional[str] = None


class AsistenciaEstudianteOut(BaseModel):
    model_config = _out()
    id: int
    tenant_id: int
    estudiante_id: int
    seccion_id: Optional[int]
    fecha: date
    estado: str


class AsistenciaDocenteCreate(BaseModel):
    docente_id: int
    fecha: date
    hora_entrada: Optional[time] = None
    hora_salida: Optional[time] = None
    estado: str = "presente"


class AsistenciaDocenteUpdate(BaseModel):
    docente_id: Optional[int] = None
    fecha: Optional[date] = None
    hora_entrada: Optional[time] = None
    hora_salida: Optional[time] = None
    estado: Optional[str] = None


class AsistenciaDocenteOut(BaseModel):
    model_config = _out()
    id: int
    tenant_id: int
    docente_id: int
    fecha: date
    hora_entrada: Optional[time]
    hora_salida: Optional[time]
    estado: str


class JustificacionCreate(BaseModel):
    asistencia_id: Optional[int] = None
    estudiante_id: Optional[int] = None
    motivo: str
    estado: str = "pendiente"
    archivo_url: Optional[str] = None


class JustificacionUpdate(BaseModel):
    asistencia_id: Optional[int] = None
    estudiante_id: Optional[int] = None
    motivo: Optional[str] = None
    estado: Optional[str] = None
    archivo_url: Optional[str] = None


class JustificacionOut(BaseModel):
    model_config = _out()
    id: int
    tenant_id: int
    asistencia_id: Optional[int]
    estudiante_id: Optional[int]
    motivo: str
    estado: str
    archivo_url: Optional[str]
