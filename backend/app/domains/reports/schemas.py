"""Esquemas Pydantic del módulo Reportes."""
from __future__ import annotations

from typing import Optional

from pydantic import BaseModel, ConfigDict, Field


def _out() -> ConfigDict:
    return ConfigDict(from_attributes=True)


class ReporteCreate(BaseModel):
    nombre: str = Field(max_length=160)
    modulo: str = Field(max_length=40)
    parametros_json: Optional[str] = None
    creado_por: Optional[int] = None
    is_public: bool = False


class ReporteUpdate(BaseModel):
    nombre: Optional[str] = None
    modulo: Optional[str] = None
    parametros_json: Optional[str] = None
    creado_por: Optional[int] = None
    is_public: Optional[bool] = None


class ReporteOut(BaseModel):
    model_config = _out()
    id: int
    tenant_id: int
    nombre: str
    modulo: str
    parametros_json: Optional[str]
    creado_por: Optional[int]
    is_public: bool


class IndicadorCreate(BaseModel):
    nombre: str = Field(max_length=160)
    modulo: str = Field(max_length=40)
    formula: Optional[str] = None
    unidad: Optional[str] = None
    meta: float = 0


class IndicadorUpdate(BaseModel):
    nombre: Optional[str] = None
    modulo: Optional[str] = None
    formula: Optional[str] = None
    unidad: Optional[str] = None
    meta: Optional[float] = None


class IndicadorOut(BaseModel):
    model_config = _out()
    id: int
    tenant_id: int
    nombre: str
    modulo: str
    formula: Optional[str]
    unidad: Optional[str]
    meta: float
