"""Router del módulo Comunicación (CRUD genérico + envío, módulo RBAC `communication`)."""
from __future__ import annotations

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.common.crud import build_crud_router
from app.core.deps import RequirePermission, get_tenant
from app.core.exceptions import NotFoundError
from app.domains.communication import models, schemas
from app.domains.communication.service import CommunicationService
from app.infrastructure.db.session import get_db
from app.common.response import ApiResponse

crud_routers = [
    build_crud_router(models.Plantilla, schemas.PlantillaCreate, schemas.PlantillaUpdate, schemas.PlantillaOut, "/plantillas", "Plantilla", "communication"),
    build_crud_router(models.Correo, schemas.CorreoCreate, schemas.CorreoUpdate, schemas.CorreoOut, "/correos", "Correo", "communication"),
    build_crud_router(models.Sms, schemas.SmsCreate, schemas.SmsUpdate, schemas.SmsOut, "/sms", "SMS", "communication"),
    build_crud_router(models.NotificacionPush, schemas.NotificacionPushCreate, schemas.NotificacionPushUpdate, schemas.NotificacionPushOut, "/push", "Notificación Push", "communication"),
    build_crud_router(models.MensajeWhatsapp, schemas.MensajeWhatsappCreate, schemas.MensajeWhatsappUpdate, schemas.MensajeWhatsappOut, "/whatsapp", "WhatsApp", "communication"),
]

calc_router = APIRouter(tags=["Comunicación - Envío"])


@calc_router.post("/correos/{correo_id}/enviar", response_model=ApiResponse[dict])
def enviar_correo(
    correo_id: int,
    _: object = Depends(RequirePermission("communication:create")),
    db: Session = Depends(get_db),
    _t: int = Depends(get_tenant),
):
    data = CommunicationService(db).enviar_correo(correo_id)
    return ApiResponse(message="Correo enviado", data=data)


@calc_router.post("/sms/{sms_id}/enviar", response_model=ApiResponse[dict])
def enviar_sms(
    sms_id: int,
    _: object = Depends(RequirePermission("communication:create")),
    db: Session = Depends(get_db),
    _t: int = Depends(get_tenant),
):
    data = CommunicationService(db).enviar_sms(sms_id)
    return ApiResponse(message="SMS enviado", data=data)


@calc_router.post("/whatsapp/{whatsapp_id}/enviar", response_model=ApiResponse[dict])
def enviar_whatsapp(
    whatsapp_id: int,
    _: object = Depends(RequirePermission("communication:create")),
    db: Session = Depends(get_db),
    _t: int = Depends(get_tenant),
):
    data = CommunicationService(db).enviar_whatsapp(whatsapp_id)
    return ApiResponse(message="WhatsApp enviado", data=data)


@calc_router.post("/push/{push_id}/enviar", response_model=ApiResponse[dict])
def enviar_push(
    push_id: int,
    _: object = Depends(RequirePermission("communication:create")),
    db: Session = Depends(get_db),
    _t: int = Depends(get_tenant),
):
    data = CommunicationService(db).enviar_push(push_id)
    return ApiResponse(message="Notificación push enviada", data=data)


ROUTERS = crud_routers + [calc_router]
