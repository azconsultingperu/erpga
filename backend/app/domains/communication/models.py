"""Modelos del módulo Comunicación.

Centraliza plantillas y el log de envíos por canal (correo, SMS, push, WhatsApp)
para trazabilidad y reintentos. La entrega real se integra vía proveedores externos.
"""
from __future__ import annotations

from datetime import datetime

from sqlalchemy import String, Text, Boolean, DateTime, ForeignKey
from sqlalchemy.orm import Mapped, mapped_column

from app.infrastructure.db.base import Base, TimestampMixin, TenantScopedMixin


class Plantilla(Base, TimestampMixin, TenantScopedMixin):
    __tablename__ = "plantillas"

    id: Mapped[int] = mapped_column(primary_key=True)
    nombre: Mapped[str] = mapped_column(String(120), nullable=False)
    tipo: Mapped[str] = mapped_column(String(20), default="correo")
    asunto: Mapped[str | None] = mapped_column(String(200))
    cuerpo: Mapped[str | None] = mapped_column(Text)


class Correo(Base, TimestampMixin, TenantScopedMixin):
    __tablename__ = "correos"

    id: Mapped[int] = mapped_column(primary_key=True)
    destinatario: Mapped[str] = mapped_column(String(200), nullable=False)
    asunto: Mapped[str] = mapped_column(String(200), nullable=False)
    cuerpo: Mapped[str | None] = mapped_column(Text)
    estado: Mapped[str] = mapped_column(String(20), default="pendiente")
    fecha_envio: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    usuario_id: Mapped[int | None] = mapped_column(ForeignKey("users.id", ondelete="SET NULL"), index=True)


class Sms(Base, TimestampMixin, TenantScopedMixin):
    __tablename__ = "sms"

    id: Mapped[int] = mapped_column(primary_key=True)
    telefono: Mapped[str] = mapped_column(String(20), nullable=False)
    mensaje: Mapped[str] = mapped_column(Text, nullable=False)
    estado: Mapped[str] = mapped_column(String(20), default="pendiente")
    fecha_envio: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))


class NotificacionPush(Base, TimestampMixin, TenantScopedMixin):
    __tablename__ = "notificaciones_push"

    id: Mapped[int] = mapped_column(primary_key=True)
    usuario_id: Mapped[int | None] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"), index=True)
    titulo: Mapped[str] = mapped_column(String(160), nullable=False)
    mensaje: Mapped[str | None] = mapped_column(Text)
    leida: Mapped[bool] = mapped_column(Boolean, default=False)
    fecha: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)


class MensajeWhatsapp(Base, TimestampMixin, TenantScopedMixin):
    __tablename__ = "mensajes_whatsapp"

    id: Mapped[int] = mapped_column(primary_key=True)
    telefono: Mapped[str] = mapped_column(String(20), nullable=False)
    mensaje: Mapped[str] = mapped_column(Text, nullable=False)
    estado: Mapped[str] = mapped_column(String(20), default="pendiente")
    fecha_envio: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
