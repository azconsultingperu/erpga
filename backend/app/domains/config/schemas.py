"""Esquemas Pydantic del módulo Configuración.

Cada entidad expone Create (entrada), Update (entrada parcial) y Out (salida).
Uso de `from_attributes` para mapear modelos ORM → DTO.
"""
from __future__ import annotations

from datetime import date, time
from typing import Optional

from pydantic import BaseModel, ConfigDict, Field


def _out() -> ConfigDict:
    return ConfigDict(from_attributes=True)


# ---- Sede ----
class SedeCreate(BaseModel):
    codigo: str = Field(max_length=20)
    nombre: str = Field(max_length=160)
    direccion: Optional[str] = None
    telefono: Optional[str] = None
    is_active: bool = True


class SedeUpdate(BaseModel):
    codigo: Optional[str] = None
    nombre: Optional[str] = None
    direccion: Optional[str] = None
    telefono: Optional[str] = None
    is_active: Optional[bool] = None


class SedeOut(BaseModel):
    model_config = _out()
    id: int
    tenant_id: int
    codigo: str
    nombre: str
    direccion: Optional[str]
    telefono: Optional[str]
    is_active: bool


# ---- Carrera ----
class CarreraCreate(BaseModel):
    sede_id: Optional[int] = None
    codigo: str = Field(max_length=20)
    nombre: str = Field(max_length=160)
    nivel: str = "Técnica"
    duracion_ciclos: int = 6
    is_active: bool = True


class CarreraUpdate(BaseModel):
    sede_id: Optional[int] = None
    codigo: Optional[str] = None
    nombre: Optional[str] = None
    nivel: Optional[str] = None
    duracion_ciclos: Optional[int] = None
    is_active: Optional[bool] = None


class CarreraOut(BaseModel):
    model_config = _out()
    id: int
    tenant_id: int
    sede_id: Optional[int]
    codigo: str
    nombre: str
    nivel: str
    duracion_ciclos: int
    is_active: bool


# ---- Especialidad ----
class EspecialidadCreate(BaseModel):
    carrera_id: int
    codigo: str = Field(max_length=20)
    nombre: str = Field(max_length=160)
    is_active: bool = True


class EspecialidadUpdate(BaseModel):
    carrera_id: Optional[int] = None
    codigo: Optional[str] = None
    nombre: Optional[str] = None
    is_active: Optional[bool] = None


class EspecialidadOut(BaseModel):
    model_config = _out()
    id: int
    tenant_id: int
    carrera_id: int
    codigo: str
    nombre: str
    is_active: bool


# ---- Programa ----
class ProgramaCreate(BaseModel):
    carrera_id: int
    codigo: str = Field(max_length=20)
    nombre: str = Field(max_length=160)
    is_active: bool = True


class ProgramaUpdate(BaseModel):
    carrera_id: Optional[int] = None
    codigo: Optional[str] = None
    nombre: Optional[str] = None
    is_active: Optional[bool] = None


class ProgramaOut(BaseModel):
    model_config = _out()
    id: int
    tenant_id: int
    carrera_id: int
    codigo: str
    nombre: str
    is_active: bool


# ---- Periodo ----
class PeriodoCreate(BaseModel):
    nombre: str = Field(max_length=40)
    fecha_inicio: date
    fecha_fin: date
    estado: str = "activo"
    is_active: bool = True


class PeriodoUpdate(BaseModel):
    nombre: Optional[str] = None
    fecha_inicio: Optional[date] = None
    fecha_fin: Optional[date] = None
    estado: Optional[str] = None
    is_active: Optional[bool] = None


class PeriodoOut(BaseModel):
    model_config = _out()
    id: int
    tenant_id: int
    nombre: str
    fecha_inicio: date
    fecha_fin: date
    estado: str
    is_active: bool


# ---- Semestre ----
class SemestreCreate(BaseModel):
    periodo_id: int
    nombre: str = Field(max_length=20)
    fecha_inicio: date
    fecha_fin: date
    is_active: bool = True


class SemestreUpdate(BaseModel):
    periodo_id: Optional[int] = None
    nombre: Optional[str] = None
    fecha_inicio: Optional[date] = None
    fecha_fin: Optional[date] = None
    is_active: Optional[bool] = None


class SemestreOut(BaseModel):
    model_config = _out()
    id: int
    tenant_id: int
    periodo_id: int
    nombre: str
    fecha_inicio: date
    fecha_fin: date
    is_active: bool


# ---- Ciclo ----
class CicloCreate(BaseModel):
    numero: int
    nombre: str = Field(max_length=40)
    is_active: bool = True


class CicloUpdate(BaseModel):
    numero: Optional[int] = None
    nombre: Optional[str] = None
    is_active: Optional[bool] = None


class CicloOut(BaseModel):
    model_config = _out()
    id: int
    tenant_id: int
    numero: int
    nombre: str
    is_active: bool


# ---- Aula ----
class AulaCreate(BaseModel):
    sede_id: Optional[int] = None
    nombre: str = Field(max_length=40)
    capacidad: int = 30
    tipo: str = "aula"
    is_active: bool = True


class AulaUpdate(BaseModel):
    sede_id: Optional[int] = None
    nombre: Optional[str] = None
    capacidad: Optional[int] = None
    tipo: Optional[str] = None
    is_active: Optional[bool] = None


class AulaOut(BaseModel):
    model_config = _out()
    id: int
    tenant_id: int
    sede_id: Optional[int]
    nombre: str
    capacidad: int
    tipo: str
    is_active: bool


# ---- Turno ----
class TurnoCreate(BaseModel):
    nombre: str = Field(max_length=40)
    hora_inicio: time
    hora_fin: time
    is_active: bool = True


class TurnoUpdate(BaseModel):
    nombre: Optional[str] = None
    hora_inicio: Optional[time] = None
    hora_fin: Optional[time] = None
    is_active: Optional[bool] = None


class TurnoOut(BaseModel):
    model_config = _out()
    id: int
    tenant_id: int
    nombre: str
    hora_inicio: time
    hora_fin: time
    is_active: bool


# ---- Modalidad ----
class ModalidadCreate(BaseModel):
    nombre: str = Field(max_length=40)
    is_active: bool = True


class ModalidadUpdate(BaseModel):
    nombre: Optional[str] = None
    is_active: Optional[bool] = None


class ModalidadOut(BaseModel):
    model_config = _out()
    id: int
    tenant_id: int
    nombre: str
    is_active: bool


# ---- TipoMatricula ----
class TipoMatriculaCreate(BaseModel):
    nombre: str = Field(max_length=60)
    descripcion: Optional[str] = None
    is_active: bool = True


class TipoMatriculaUpdate(BaseModel):
    nombre: Optional[str] = None
    descripcion: Optional[str] = None
    is_active: Optional[bool] = None


class TipoMatriculaOut(BaseModel):
    model_config = _out()
    id: int
    tenant_id: int
    nombre: str
    descripcion: Optional[str]
    is_active: bool


# ---- ParametroGeneral ----
class ParametroGeneralCreate(BaseModel):
    clave: str = Field(max_length=80)
    valor: Optional[str] = None
    descripcion: Optional[str] = None


class ParametroGeneralUpdate(BaseModel):
    clave: Optional[str] = None
    valor: Optional[str] = None
    descripcion: Optional[str] = None


class ParametroGeneralOut(BaseModel):
    model_config = _out()
    id: int
    tenant_id: int
    clave: str
    valor: Optional[str]
    descripcion: Optional[str]
