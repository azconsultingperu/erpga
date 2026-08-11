"""Esquemas Pydantic del módulo Personas."""
from __future__ import annotations

from datetime import date
from typing import Optional

from pydantic import BaseModel, ConfigDict, Field


def _out() -> ConfigDict:
    return ConfigDict(from_attributes=True)


# ---- Persona (registro universal) ----
class PersonaCreate(BaseModel):
    tipo: str = Field(pattern="^(estudiante|docente|administrativo|padre|egresado)$")
    tipo_documento: str = "DNI"
    numero_documento: str = Field(max_length=20)
    nombres: str = Field(max_length=120)
    apellidos: str = Field(max_length=120)
    fecha_nacimiento: Optional[date] = None
    sexo: Optional[str] = None
    direccion: Optional[str] = None
    telefono: Optional[str] = None
    email: Optional[str] = None
    estado: str = "activo"


class PersonaUpdate(BaseModel):
    tipo: Optional[str] = None
    tipo_documento: Optional[str] = None
    numero_documento: Optional[str] = None
    nombres: Optional[str] = None
    apellidos: Optional[str] = None
    fecha_nacimiento: Optional[date] = None
    sexo: Optional[str] = None
    direccion: Optional[str] = None
    telefono: Optional[str] = None
    email: Optional[str] = None
    estado: Optional[str] = None


class PersonaOut(BaseModel):
    model_config = _out()
    id: int
    tenant_id: int
    tipo: str
    tipo_documento: str
    numero_documento: str
    nombres: str
    apellidos: str
    fecha_nacimiento: Optional[date]
    sexo: Optional[str]
    direccion: Optional[str]
    telefono: Optional[str]
    email: Optional[str]
    estado: str


# ---- Estudiante ----
class EstudianteCreate(BaseModel):
    persona_id: int
    codigo_matricula: str = Field(max_length=30)
    carrera_id: Optional[int] = None
    fecha_ingreso: date
    estado_academico: str = "activo"


class EstudianteUpdate(BaseModel):
    persona_id: Optional[int] = None
    codigo_matricula: Optional[str] = None
    carrera_id: Optional[int] = None
    fecha_ingreso: Optional[date] = None
    estado_academico: Optional[str] = None


class EstudianteOut(BaseModel):
    model_config = _out()
    id: int
    tenant_id: int
    persona_id: int
    codigo_matricula: str
    carrera_id: Optional[int]
    fecha_ingreso: date
    estado_academico: str


# ---- Docente ----
class DocenteCreate(BaseModel):
    persona_id: int
    codigo_docente: str = Field(max_length=30)
    grado_academico: Optional[str] = None
    especialidad: Optional[str] = None
    fecha_ingreso: date
    activo: bool = True


class DocenteUpdate(BaseModel):
    persona_id: Optional[int] = None
    codigo_docente: Optional[str] = None
    grado_academico: Optional[str] = None
    especialidad: Optional[str] = None
    fecha_ingreso: Optional[date] = None
    activo: Optional[bool] = None


class DocenteOut(BaseModel):
    model_config = _out()
    id: int
    tenant_id: int
    persona_id: int
    codigo_docente: str
    grado_academico: Optional[str]
    especialidad: Optional[str]
    fecha_ingreso: date
    activo: bool


# ---- Administrativo ----
class AdministrativoCreate(BaseModel):
    persona_id: int
    codigo: str = Field(max_length=30)
    cargo: Optional[str] = None


class AdministrativoUpdate(BaseModel):
    persona_id: Optional[int] = None
    codigo: Optional[str] = None
    cargo: Optional[str] = None


class AdministrativoOut(BaseModel):
    model_config = _out()
    id: int
    tenant_id: int
    persona_id: int
    codigo: str
    cargo: Optional[str]


# ---- Padre ----
class PadreCreate(BaseModel):
    persona_id: int
    parentesco: Optional[str] = None
    ocupacion: Optional[str] = None
    telefono_emergencia: Optional[str] = None


class PadreUpdate(BaseModel):
    persona_id: Optional[int] = None
    parentesco: Optional[str] = None
    ocupacion: Optional[str] = None
    telefono_emergencia: Optional[str] = None


class PadreOut(BaseModel):
    model_config = _out()
    id: int
    tenant_id: int
    persona_id: int
    parentesco: Optional[str]
    ocupacion: Optional[str]
    telefono_emergencia: Optional[str]


# ---- Egresado ----
class EgresadoCreate(BaseModel):
    persona_id: int
    fecha_egreso: date
    resolucion: Optional[str] = None
    mencion: Optional[str] = None


class EgresadoUpdate(BaseModel):
    persona_id: Optional[int] = None
    fecha_egreso: Optional[date] = None
    resolucion: Optional[str] = None
    mencion: Optional[str] = None


class EgresadoOut(BaseModel):
    model_config = _out()
    id: int
    tenant_id: int
    persona_id: int
    fecha_egreso: date
    resolucion: Optional[str]
    mencion: Optional[str]
