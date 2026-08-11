"""Servicios de cálculo del módulo Tesorería.

Incluye generación automática de moras por vencimiento, cálculo de saldo
pendiente (incluyendo moras impagas) y cierre de caja.
"""
from __future__ import annotations

from datetime import date

from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.domains.treasury.models import Caja, Descuento, Beca, Mora, Pago, Pension
from app.infrastructure.db.base import current_tenant_id

MORA_TASA_DIARIA = 0.01
MORA_DIAS_GRACIA = 0


def calcular_mora(monto: float, dias_atraso: int, tasa_diaria: float = MORA_TASA_DIARIA) -> float:
    """Monto de mora = monto * tasa_diaria * días de atraso (después de gracia)."""
    if dias_atraso <= MORA_DIAS_GRACIA:
        return 0.0
    return round(monto * tasa_diaria * dias_atraso, 2)


class TreasuryService:
    def __init__(self, db: Session):
        self.db = db

    def saldo_pendiente(self, pension_id: int) -> float:
        pension = self.db.get(Pension, pension_id)
        if pension is None:
            return 0.0
        moras = self.db.execute(
            select(func.coalesce(func.sum(Mora.monto), 0.0)).where(
                Mora.pension_id == pension_id, Mora.pagado.is_(False)
            )
        ).scalar()
        return round(pension.monto - pension.monto_pagado + float(moras or 0.0), 2)

    def resumen_pension(self, pension_id: int) -> dict | None:
        """Saldo real de una pensión aplicando descuentos globales, becas del
        estudiante y moras impagas. El saldo nunca es negativo."""
        pension = self.db.get(Pension, pension_id)
        if pension is None:
            return None
        moras = self.db.execute(
            select(func.coalesce(func.sum(Mora.monto), 0.0)).where(
                Mora.pension_id == pension_id, Mora.pagado.is_(False)
            )
        ).scalar() or 0.0

        descuentos = self.db.execute(
            select(Descuento).where(Descuento.is_active.is_(True))
        ).scalars().all()
        monto_descuento = sum(d.monto_fijo for d in descuentos)
        monto_descuento += sum(d.porcentaje / 100.0 * pension.monto for d in descuentos)

        becas = self.db.execute(
            select(Beca).where(Beca.estudiante_id == pension.estudiante_id, Beca.estado == "activa")
        ).scalars().all()
        monto_beca = sum(b.porcentaje / 100.0 * pension.monto for b in becas)

        saldo = pension.monto - pension.monto_pagado - monto_descuento - monto_beca + float(moras)
        saldo = round(max(saldo, 0.0), 2)
        return {
            "monto": pension.monto,
            "monto_pagado": pension.monto_pagado,
            "descuentos": round(monto_descuento, 2),
            "becas": round(monto_beca, 2),
            "moras": round(float(moras), 2),
            "saldo": saldo,
        }

    def generar_mora(self, pension_id: int, hoy: date | None = None) -> Mora | None:
        """Crea una mora si la pensión está vencida y aún no tiene mora.

        Devuelve la mora creada o None (no vencida / ya existe).
        """
        hoy = hoy or date.today()
        pension = self.db.get(Pension, pension_id)
        if pension is None or pension.estado != "pendiente":
            return None
        if pension.fecha_vencimiento >= hoy:
            return None
        existe = self.db.execute(select(Mora).where(Mora.pension_id == pension_id)).first()
        if existe is not None:
            return None
        dias = (hoy - pension.fecha_vencimiento).days
        mora = Mora(
            pension_id=pension.id,
            monto=calcular_mora(pension.monto, dias),
            fecha=hoy,
            tenant_id=current_tenant_id.get(),
        )
        self.db.add(mora)
        self.db.flush()
        return mora

    def cierre_caja(self, caja_id: int, fecha: date) -> dict:
        total = self.db.execute(
            select(func.coalesce(func.sum(Pago.monto), 0.0)).where(
                Pago.caja_id == caja_id, Pago.fecha == fecha
            )
        ).scalar()
        return {"caja_id": caja_id, "fecha": fecha.isoformat(), "total": round(float(total or 0.0), 2)}

    def cierre_caja_detallado(self, caja_id: int, fecha: date) -> dict:
        pagos = self.db.execute(
            select(Pago).where(Pago.caja_id == caja_id, Pago.fecha == fecha)
        ).scalars().all()
        total = sum(p.monto for p in pagos)
        por_metodo: dict[str, float] = {}
        for p in pagos:
            por_metodo[p.metodo_pago] = round(por_metodo.get(p.metodo_pago, 0.0) + p.monto, 2)
        return {
            "caja_id": caja_id,
            "fecha": fecha.isoformat(),
            "total": round(total, 2),
            "cantidad": len(pagos),
            "por_metodo": por_metodo,
        }
