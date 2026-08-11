"""Router del módulo Tesorería (CRUD genérico + cálculos, módulo RBAC `treasury`)."""
from __future__ import annotations

from datetime import date

from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.common.crud import build_crud_router
from app.core.deps import RequirePermission, get_tenant
from app.core.exceptions import NotFoundError
from app.domains.treasury import models, schemas
from app.domains.treasury.service import TreasuryService
from app.infrastructure.db.session import get_db
from app.common.response import ApiResponse

crud_routers = [
    build_crud_router(models.Caja, schemas.CajaCreate, schemas.CajaUpdate, schemas.CajaOut, "/cajas", "Caja", "treasury"),
    build_crud_router(models.Concepto, schemas.ConceptoCreate, schemas.ConceptoUpdate, schemas.ConceptoOut, "/conceptos", "Concepto", "treasury"),
    build_crud_router(models.Pension, schemas.PensionCreate, schemas.PensionUpdate, schemas.PensionOut, "/pensiones", "Pensión", "treasury"),
    build_crud_router(models.Pago, schemas.PagoCreate, schemas.PagoUpdate, schemas.PagoOut, "/pagos", "Pago", "treasury"),
    build_crud_router(models.Descuento, schemas.DescuentoCreate, schemas.DescuentoUpdate, schemas.DescuentoOut, "/descuentos", "Descuento", "treasury"),
    build_crud_router(models.Beca, schemas.BecaCreate, schemas.BecaUpdate, schemas.BecaOut, "/becas", "Beca", "treasury"),
    build_crud_router(models.Mora, schemas.MoraCreate, schemas.MoraUpdate, schemas.MoraOut, "/moras", "Mora", "treasury"),
    build_crud_router(models.Comprobante, schemas.ComprobanteCreate, schemas.ComprobanteUpdate, schemas.ComprobanteOut, "/comprobantes", "Comprobante", "treasury"),
]

calc_router = APIRouter(tags=["Tesorería - Cálculos"])


@calc_router.post("/pensiones/{pension_id}/generar-mora", response_model=ApiResponse)
def generar_mora(
    pension_id: int,
    _: object = Depends(RequirePermission("treasury:edit")),
    db: Session = Depends(get_db),
    _t: int = Depends(get_tenant),
):
    mora = TreasuryService(db).generar_mora(pension_id)
    if mora is None:
        return ApiResponse[dict](message="No se generó mora (no vencida o ya existe)", data=None)
    db.commit()
    return ApiResponse[dict](message="Mora generada", data={"mora_id": mora.id, "monto": mora.monto})


@calc_router.get("/cajas/{caja_id}/cierre", response_model=ApiResponse[dict])
def cierre_caja(
    caja_id: int,
    fecha: date = Query(...),
    _: object = Depends(RequirePermission("treasury:view")),
    db: Session = Depends(get_db),
    _t: int = Depends(get_tenant),
):
    data = TreasuryService(db).cierre_caja(caja_id, fecha)
    return ApiResponse(message="Cierre de caja", data=data)


@calc_router.get("/cajas/{caja_id}/cierre-detallado", response_model=ApiResponse[dict])
def cierre_caja_detallado(
    caja_id: int,
    fecha: date = Query(...),
    _: object = Depends(RequirePermission("treasury:view")),
    db: Session = Depends(get_db),
    _t: int = Depends(get_tenant),
):
    data = TreasuryService(db).cierre_caja_detallado(caja_id, fecha)
    return ApiResponse(message="Cierre de caja detallado", data=data)


@calc_router.get("/pensiones/{pension_id}/saldo", response_model=ApiResponse[dict])
def saldo_pension(
    pension_id: int,
    _: object = Depends(RequirePermission("treasury:view")),
    db: Session = Depends(get_db),
    _t: int = Depends(get_tenant),
):
    data = TreasuryService(db).resumen_pension(pension_id)
    if data is None:
        raise NotFoundError("Pensión no encontrada")
    return ApiResponse(message="Resumen de pensión", data=data)


ROUTERS = crud_routers + [calc_router]
