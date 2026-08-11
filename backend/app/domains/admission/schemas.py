"""Esquemas Pydantic del módulo Admisión."""
from __future__ import annotations

from datetime import date
from typing import Optional

from pydantic import BaseModel, ConfigDict, Field


def _out() -> ConfigDict:
    return ConfigDict(from_attributes=True)


class InscripcionCreate(BaseModel):
    persona_id: int
    carrera_id: int
    periodo_id: Optional[int] = None
    fecha: date
    estado: str = "pendiente"
    puntaje: float = 0
    observacion: Optional[str] = None


class InscripcionUpdate(BaseModel):
    persona_id: Optional[int] = None
    carrera_id: Optional[int] = None
    periodo_id: Optional[int] = None
    fecha: Optional[date] = None
    estado: Optional[str] = None
    puntaje: Optional[float] = None
    observacion: Optional[str] = None


class InscripcionOut(BaseModel):
    model_config = _out()
    id: int
    tenant_id: int
    persona_id: int
    carrera_id: int
    periodo_id: Optional[int]
    fecha: date
    estado: str
    puntaje: float
    observacion: Optional[str]


class AdmisionEvaluacionCreate(BaseModel):
    inscripcion_id: int
    nombre: str = Field(max_length=120)
    nota: float = 0
    peso: float = 1


class AdmisionEvaluacionUpdate(BaseModel):
    inscripcion_id: Optional[int] = None
    nombre: Optional[str] = None
    nota: Optional[float] = None
    peso: Optional[float] = None


class AdmisionEvaluacionOut(BaseModel):
    model_config = _out()
    id: int
    tenant_id: int
    inscripcion_id: int
    nombre: str
    nota: float
    peso: float


class AdmisionResultadoCreate(BaseModel):
    inscripcion_id: int
    admitido: bool = False
    resolucion: Optional[str] = None
    observacion: Optional[str] = None


class AdmisionResultadoUpdate(BaseModel):
    inscripcion_id: Optional[int] = None
    admitido: Optional[bool] = None
    resolucion: Optional[str] = None
    observacion: Optional[str] = None


class AdmisionResultadoOut(BaseModel):
    model_config = _out()
    id: int
    tenant_id: int
    inscripcion_id: int
    admitido: bool
    resolucion: Optional[str]
    observacion: Optional[str]


class DocumentoCreate(BaseModel):
    persona_id: int
    tipo_documento: str = Field(max_length=60)
    archivo_url: Optional[str] = None
    verificado: bool = False


class DocumentoUpdate(BaseModel):
    persona_id: Optional[int] = None
    tipo_documento: Optional[str] = None
    archivo_url: Optional[str] = None
    verificado: Optional[bool] = None


class DocumentoOut(BaseModel):
    model_config = _out()
    id: int
    tenant_id: int
    persona_id: int
    tipo_documento: str
    archivo_url: Optional[str]
    verificado: bool
