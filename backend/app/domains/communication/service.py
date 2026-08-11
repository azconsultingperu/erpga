"""Servicios de envío del módulo Comunicación.

La entrega real se delega a proveedores externos (SMTP, Twilio, FCM, WhatsApp
Business). Para desarrollo y pruebas se usa un `MockProvider` que simula la
entrega sin red; basta con sustituir `_mock_send` por el cliente real.
"""
from __future__ import annotations

from datetime import datetime

from sqlalchemy.orm import Session

from app.core.exceptions import NotFoundError
from app.domains.communication.models import (
    Correo, MensajeWhatsapp, NotificacionPush, Sms,
)


class CommunicationService:
    def __init__(self, db: Session):
        self.db = db

    def _mock_send(self, canal: str, destino: str, asunto: str | None = None,
                   cuerpo: str | None = None) -> dict:
        # Simula la entrega a través de un proveedor externo.
        return {"canal": canal, "destino": destino, "entregado": True, "proveedor": "mock"}

    def enviar_correo(self, correo_id: int) -> dict:
        c = self.db.get(Correo, correo_id)
        if c is None:
            raise NotFoundError("Correo no encontrado")
        res = self._mock_send("correo", c.destinatario, c.asunto, c.cuerpo)
        c.estado = "enviado" if res["entregado"] else "error"
        c.fecha_envio = datetime.utcnow()
        self.db.commit()
        self.db.refresh(c)
        return {"id": c.id, "estado": c.estado, "detalle": res}

    def enviar_sms(self, sms_id: int) -> dict:
        s = self.db.get(Sms, sms_id)
        if s is None:
            raise NotFoundError("SMS no encontrado")
        res = self._mock_send("sms", s.telefono, cuerpo=s.mensaje)
        s.estado = "enviado" if res["entregado"] else "error"
        s.fecha_envio = datetime.utcnow()
        self.db.commit()
        self.db.refresh(s)
        return {"id": s.id, "estado": s.estado, "detalle": res}

    def enviar_whatsapp(self, whatsapp_id: int) -> dict:
        m = self.db.get(MensajeWhatsapp, whatsapp_id)
        if m is None:
            raise NotFoundError("Mensaje de WhatsApp no encontrado")
        res = self._mock_send("whatsapp", m.telefono, cuerpo=m.mensaje)
        m.estado = "enviado" if res["entregado"] else "error"
        m.fecha_envio = datetime.utcnow()
        self.db.commit()
        self.db.refresh(m)
        return {"id": m.id, "estado": m.estado, "detalle": res}

    def enviar_push(self, push_id: int) -> dict:
        p = self.db.get(NotificacionPush, push_id)
        if p is None:
            raise NotFoundError("Notificación push no encontrada")
        p.fecha = datetime.utcnow()
        self.db.commit()
        self.db.refresh(p)
        return {"id": p.id, "estado": "enviado", "detalle": {"canal": "push", "entregado": True}}
