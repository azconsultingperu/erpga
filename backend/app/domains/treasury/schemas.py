"""Esquemas Pydantic del módulo Tesorería."""
from __future__ import annotations

from datetime import date
from typing import Optional

from pydantic import BaseModel, ConfigDict, Field


def _out() -> ConfigDict:
    return ConfigDict(from_attributes=True)


class CajaCreate(BaseModel):
    nombre: str = Field(max_length=80)
    responsable: Optional[str] = None
    saldo_inicial: float = 0
    saldo_actual: float = 0
    is_active: bool = True


class CajaUpdate(BaseModel):
    nombre: Optional[str] = None
    responsable: Optional[str] = None
    saldo_inicial: Optional[float] = None
    saldo_actual: Optional[float] = None
    is_active: Optional[bool] = None


class CajaOut(BaseModel):
    model_config = _out()
    id: int
    tenant_id: int
    nombre: str
    responsable: Optional[str]
    saldo_inicial: float
    saldo_actual: float
    is_active: bool


class ConceptoCreate(BaseModel):
    nombre: str = Field(max_length=120)
    tipo: str = "ingreso"
    monto_referencia: float = 0
    is_active: bool = True


class ConceptoUpdate(BaseModel):
    nombre: Optional[str] = None
    tipo: Optional[str] = None
    monto_referencia: Optional[float] = None
    is_active: Optional[bool] = None


class ConceptoOut(BaseModel):
    model_config = _out()
    id: int
    tenant_id: int
    nombre: str
    tipo: str
    monto_referencia: float
    is_active: bool


class PensionCreate(BaseModel):
    estudiante_id: int
    periodo_id: Optional[int] = None
    concepto_id: Optional[int] = None
    monto: float = 0
    fecha_vencimiento: date
    monto_pagado: float = 0
    estado: str = "pendiente"


class PensionUpdate(BaseModel):
    estudiante_id: Optional[int] = None
    periodo_id: Optional[int] = None
    concepto_id: Optional[int] = None
    monto: Optional[float] = None
    fecha_vencimiento: Optional[date] = None
    fecha_pago: Optional[date] = None
    monto_pagado: Optional[float] = None
    estado: Optional[str] = None


class PensionOut(BaseModel):
    model_config = _out()
    id: int
    tenant_id: int
    estudiante_id: int
    periodo_id: Optional[int]
    concepto_id: Optional[int]
    monto: float
    fecha_vencimiento: date
    fecha_pago: Optional[date]
    monto_pagado: float
    estado: str


class PagoCreate(BaseModel):
    estudiante_id: Optional[int] = None
    concepto_id: Optional[int] = None
    caja_id: Optional[int] = None
    monto: float = 0
    fecha: date
    metodo_pago: str = "efectivo"
    comprobante: Optional[str] = None
    referencia: Optional[str] = None


class PagoUpdate(BaseModel):
    estudiante_id: Optional[int] = None
    concepto_id: Optional[int] = None
    caja_id: Optional[int] = None
    monto: Optional[float] = None
    fecha: Optional[date] = None
    metodo_pago: Optional[str] = None
    comprobante: Optional[str] = None
    referencia: Optional[str] = None


class PagoOut(BaseModel):
    model_config = _out()
    id: int
    tenant_id: int
    estudiante_id: Optional[int]
    concepto_id: Optional[int]
    caja_id: Optional[int]
    monto: float
    fecha: date
    metodo_pago: str
    comprobante: Optional[str]
    referencia: Optional[str]


class DescuentoCreate(BaseModel):
    nombre: str = Field(max_length=120)
    porcentaje: float = 0
    monto_fijo: float = 0
    is_active: bool = True


class DescuentoUpdate(BaseModel):
    nombre: Optional[str] = None
    porcentaje: Optional[float] = None
    monto_fijo: Optional[float] = None
    is_active: Optional[bool] = None


class DescuentoOut(BaseModel):
    model_config = _out()
    id: int
    tenant_id: int
    nombre: str
    porcentaje: float
    monto_fijo: float
    is_active: bool


class BecaCreate(BaseModel):
    estudiante_id: int
    descripcion: Optional[str] = None
    porcentaje: float = 0
    estado: str = "activa"
    fecha_inicio: Optional[date] = None
    fecha_fin: Optional[date] = None


class BecaUpdate(BaseModel):
    estudiante_id: Optional[int] = None
    descripcion: Optional[str] = None
    porcentaje: Optional[float] = None
    estado: Optional[str] = None
    fecha_inicio: Optional[date] = None
    fecha_fin: Optional[date] = None


class BecaOut(BaseModel):
    model_config = _out()
    id: int
    tenant_id: int
    estudiante_id: int
    descripcion: Optional[str]
    porcentaje: float
    estado: str
    fecha_inicio: Optional[date]
    fecha_fin: Optional[date]


class MoraCreate(BaseModel):
    pension_id: int
    monto: float = 0
    fecha: date
    pagado: bool = False


class MoraUpdate(BaseModel):
    pension_id: Optional[int] = None
    monto: Optional[float] = None
    fecha: Optional[date] = None
    pagado: Optional[bool] = None


class MoraOut(BaseModel):
    model_config = _out()
    id: int
    tenant_id: int
    pension_id: int
    monto: float
    fecha: date
    pagado: bool


class ComprobanteCreate(BaseModel):
    tipo: str = "boleta"
    serie: str = Field(max_length=10)
    numero: int
    cliente: Optional[str] = None
    monto: float = 0
    fecha: date
    estado: str = "emitido"
    sunat_xml: Optional[str] = None


class ComprobanteUpdate(BaseModel):
    tipo: Optional[str] = None
    serie: Optional[str] = None
    numero: Optional[int] = None
    cliente: Optional[str] = None
    monto: Optional[float] = None
    fecha: Optional[date] = None
    estado: Optional[str] = None
    sunat_xml: Optional[str] = None


class ComprobanteOut(BaseModel):
    model_config = _out()
    id: int
    tenant_id: int
    tipo: str
    serie: str
    numero: int
    cliente: Optional[str]
    monto: float
    fecha: date
    estado: str
