"""Esquemas Pydantic del módulo Evaluaciones."""
from __future__ import annotations

from datetime import date
from typing import Optional

from pydantic import BaseModel, ConfigDict, Field, field_validator


def _out() -> ConfigDict:
    return ConfigDict(from_attributes=True)


def _validar_nota(v: float) -> float:
    if v < 0 or v > 20:
        raise ValueError("La nota debe estar en el rango 0-20")
    return v


class EvaluacionCreate(BaseModel):
    seccion_id: Optional[int] = None
    nombre: str = Field(max_length=160)
    tipo: str = "examen"
    peso: float = 1
    fecha: date
    is_active: bool = True


class EvaluacionUpdate(BaseModel):
    seccion_id: Optional[int] = None
    nombre: Optional[str] = None
    tipo: Optional[str] = None
    peso: Optional[float] = None
    fecha: Optional[date] = None
    is_active: Optional[bool] = None


class EvaluacionOut(BaseModel):
    model_config = _out()
    id: int
    tenant_id: int
    seccion_id: Optional[int]
    nombre: str
    tipo: str
    peso: float
    fecha: date
    is_active: bool


class NotaCreate(BaseModel):
    evaluacion_id: int
    estudiante_id: int
    nota: float = 0

    @field_validator("nota")
    @classmethod
    def _rango_nota(cls, v: float) -> float:
        return _validar_nota(v)


class NotaUpdate(BaseModel):
    evaluacion_id: Optional[int] = None
    estudiante_id: Optional[int] = None
    nota: Optional[float] = None

    @field_validator("nota")
    @classmethod
    def _rango_nota_update(cls, v: Optional[float]) -> Optional[float]:
        if v is None:
            return v
        return _validar_nota(v)


class NotaUpdate(BaseModel):
    evaluacion_id: Optional[int] = None
    estudiante_id: Optional[int] = None
    nota: Optional[float] = None


class NotaOut(BaseModel):
    model_config = _out()
    id: int
    tenant_id: int
    evaluacion_id: int
    estudiante_id: int
    nota: float


class ActaCreate(BaseModel):
    seccion_id: Optional[int] = None
    periodo_id: Optional[int] = None
    fecha: date
    estado: str = "borrador"


class ActaUpdate(BaseModel):
    seccion_id: Optional[int] = None
    periodo_id: Optional[int] = None
    fecha: Optional[date] = None
    estado: Optional[str] = None


class ActaOut(BaseModel):
    model_config = _out()
    id: int
    tenant_id: int
    seccion_id: Optional[int]
    periodo_id: Optional[int]
    fecha: date
    estado: str
