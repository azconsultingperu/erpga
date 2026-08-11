"""Esquemas Pydantic del módulo Biblioteca."""
from __future__ import annotations

from datetime import date
from typing import Optional

from pydantic import BaseModel, ConfigDict, Field


def _out() -> ConfigDict:
    return ConfigDict(from_attributes=True)


class PrestarRequest(BaseModel):
    libro_id: int
    estudiante_id: Optional[int] = None
    fecha_prestamo: Optional[date] = None


class DevolverRequest(BaseModel):
    fecha_devuelto: Optional[date] = None


class LibroCreate(BaseModel):
    titulo: str = Field(max_length=200)
    autor: Optional[str] = None
    isbn: Optional[str] = None
    editorial: Optional[str] = None
    ano: Optional[int] = None
    ejemplares: int = 1
    disponibles: int = 1
    is_active: bool = True


class LibroUpdate(BaseModel):
    titulo: Optional[str] = None
    autor: Optional[str] = None
    isbn: Optional[str] = None
    editorial: Optional[str] = None
    ano: Optional[int] = None
    ejemplares: Optional[int] = None
    disponibles: Optional[int] = None
    is_active: Optional[bool] = None


class LibroOut(BaseModel):
    model_config = _out()
    id: int
    tenant_id: int
    titulo: str
    autor: Optional[str]
    isbn: Optional[str]
    editorial: Optional[str]
    ano: Optional[int]
    ejemplares: int
    disponibles: int
    is_active: bool


class InventarioCreate(BaseModel):
    libro_id: int
    codigo_inventario: str = Field(max_length=40)
    ubicacion: Optional[str] = None
    estado: str = "disponible"


class InventarioUpdate(BaseModel):
    libro_id: Optional[int] = None
    codigo_inventario: Optional[str] = None
    ubicacion: Optional[str] = None
    estado: Optional[str] = None


class InventarioOut(BaseModel):
    model_config = _out()
    id: int
    tenant_id: int
    libro_id: int
    codigo_inventario: str
    ubicacion: Optional[str]
    estado: str


class PrestamoCreate(BaseModel):
    libro_id: int
    estudiante_id: Optional[int] = None
    fecha_prestamo: date
    fecha_devolucion: Optional[date] = None
    estado: str = "prestado"


class PrestamoUpdate(BaseModel):
    libro_id: Optional[int] = None
    estudiante_id: Optional[int] = None
    fecha_prestamo: Optional[date] = None
    fecha_devolucion: Optional[date] = None
    fecha_devuelto: Optional[date] = None
    estado: Optional[str] = None


class PrestamoOut(BaseModel):
    model_config = _out()
    id: int
    tenant_id: int
    libro_id: int
    estudiante_id: Optional[int]
    fecha_prestamo: date
    fecha_devolucion: Optional[date]
    fecha_devuelto: Optional[date]
    estado: str


class MultaCreate(BaseModel):
    prestamo_id: int
    monto: float = 0
    pagado: bool = False
    fecha: date


class MultaUpdate(BaseModel):
    prestamo_id: Optional[int] = None
    monto: Optional[float] = None
    pagado: Optional[bool] = None
    fecha: Optional[date] = None


class MultaOut(BaseModel):
    model_config = _out()
    id: int
    tenant_id: int
    prestamo_id: int
    monto: float
    pagado: bool
    fecha: date
