"""Esquemas Pydantic del módulo Comunicación."""
from __future__ import annotations

from datetime import datetime
from typing import Optional

from pydantic import BaseModel, ConfigDict, Field


def _out() -> ConfigDict:
    return ConfigDict(from_attributes=True)


class PlantillaCreate(BaseModel):
    nombre: str = Field(max_length=120)
    tipo: str = "correo"
    asunto: Optional[str] = None
    cuerpo: Optional[str] = None


class PlantillaUpdate(BaseModel):
    nombre: Optional[str] = None
    tipo: Optional[str] = None
    asunto: Optional[str] = None
    cuerpo: Optional[str] = None


class PlantillaOut(BaseModel):
    model_config = _out()
    id: int
    tenant_id: int
    nombre: str
    tipo: str
    asunto: Optional[str]
    cuerpo: Optional[str]


class CorreoCreate(BaseModel):
    destinatario: str = Field(max_length=200)
    asunto: str = Field(max_length=200)
    cuerpo: Optional[str] = None
    estado: str = "pendiente"
    usuario_id: Optional[int] = None


class CorreoUpdate(BaseModel):
    destinatario: Optional[str] = None
    asunto: Optional[str] = None
    cuerpo: Optional[str] = None
    estado: Optional[str] = None
    fecha_envio: Optional[datetime] = None
    usuario_id: Optional[int] = None


class CorreoOut(BaseModel):
    model_config = _out()
    id: int
    tenant_id: int
    destinatario: str
    asunto: str
    cuerpo: Optional[str]
    estado: str
    fecha_envio: Optional[datetime]
    usuario_id: Optional[int]


class SmsCreate(BaseModel):
    telefono: str = Field(max_length=20)
    mensaje: str
    estado: str = "pendiente"


class SmsUpdate(BaseModel):
    telefono: Optional[str] = None
    mensaje: Optional[str] = None
    estado: Optional[str] = None
    fecha_envio: Optional[datetime] = None


class SmsOut(BaseModel):
    model_config = _out()
    id: int
    tenant_id: int
    telefono: str
    mensaje: str
    estado: str
    fecha_envio: Optional[datetime]


class NotificacionPushCreate(BaseModel):
    usuario_id: Optional[int] = None
    titulo: str = Field(max_length=160)
    mensaje: Optional[str] = None
    leida: bool = False
    fecha: datetime


class NotificacionPushUpdate(BaseModel):
    usuario_id: Optional[int] = None
    titulo: Optional[str] = None
    mensaje: Optional[str] = None
    leida: Optional[bool] = None
    fecha: Optional[datetime] = None


class NotificacionPushOut(BaseModel):
    model_config = _out()
    id: int
    tenant_id: int
    usuario_id: Optional[int]
    titulo: str
    mensaje: Optional[str]
    leida: bool
    fecha: datetime


class MensajeWhatsappCreate(BaseModel):
    telefono: str = Field(max_length=20)
    mensaje: str
    estado: str = "pendiente"


class MensajeWhatsappUpdate(BaseModel):
    telefono: Optional[str] = None
    mensaje: Optional[str] = None
    estado: Optional[str] = None
    fecha_envio: Optional[datetime] = None


class MensajeWhatsappOut(BaseModel):
    model_config = _out()
    id: int
    tenant_id: int
    telefono: str
    mensaje: str
    estado: str
    fecha_envio: Optional[datetime]
