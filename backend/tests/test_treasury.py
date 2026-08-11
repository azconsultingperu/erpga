"""Pruebas de cálculo del módulo Tesorería (mora, saldo, cierre de caja)."""
from datetime import date, timedelta

from app.domains.treasury.models import Caja, Descuento, Beca, Pago, Pension
from app.domains.treasury.service import TreasuryService, calcular_mora


def test_calcular_mora_pura():
    assert calcular_mora(100, 0) == 0.0
    assert calcular_mora(100, 5, 0.01) == 5.0
    assert calcular_mora(200, 3, 0.01) == 6.0


def test_generar_mora(db, make_tenant, make_estudiante, set_tenant):
    tid = make_tenant()
    eid = make_estudiante(tid)
    set_tenant(tid)

    venc = date.today() - timedelta(days=10)
    pen = Pension(tenant_id=tid, estudiante_id=eid, monto=100.0,
                  fecha_vencimiento=venc, estado="pendiente")
    db.add(pen)
    db.commit()
    db.refresh(pen)

    svc = TreasuryService(db)
    mora = svc.generar_mora(pen.id, date.today())
    assert mora is not None
    assert mora.monto == 10.0
    # No debe duplicar la mora.
    assert svc.generar_mora(pen.id, date.today()) is None


def test_saldo_y_cierre(db, make_tenant, make_estudiante, set_tenant):
    tid = make_tenant()
    eid = make_estudiante(tid)
    set_tenant(tid)

    caja = Caja(tenant_id=tid, nombre="C1")
    db.add(caja)
    db.flush()
    db.add(Pago(tenant_id=tid, caja_id=caja.id, monto=50.0, fecha=date.today()))
    db.commit()

    svc = TreasuryService(db)
    cierre = svc.cierre_caja(caja.id, date.today())
    assert cierre["total"] == 50.0

    pen = Pension(tenant_id=tid, estudiante_id=eid, monto=100.0,
                  fecha_vencimiento=date.today(), estado="pendiente", monto_pagado=40.0)
    db.add(pen)
    db.commit()
    db.refresh(pen)
    assert svc.saldo_pendiente(pen.id) == 60.0


def test_resumen_pension_con_descuentos_y_becas(db, make_tenant, make_estudiante, set_tenant):
    tid = make_tenant()
    eid = make_estudiante(tid)
    set_tenant(tid)
    db.add(Descuento(tenant_id=tid, nombre="Promo", porcentaje=10, monto_fijo=5.0, is_active=True))
    db.add(Beca(tenant_id=tid, estudiante_id=eid, porcentaje=20, estado="activa"))
    pen = Pension(tenant_id=tid, estudiante_id=eid, monto=100.0,
                  fecha_vencimiento=date.today(), estado="pendiente")
    db.add(pen)
    db.commit()
    db.refresh(pen)

    res = TreasuryService(db).resumen_pension(pen.id)
    assert res["descuentos"] == 15.0
    assert res["becas"] == 20.0
    assert res["saldo"] == 65.0


def test_cierre_caja_detallado(db, make_tenant, make_estudiante, set_tenant):
    tid = make_tenant()
    eid = make_estudiante(tid)
    set_tenant(tid)
    caja = Caja(tenant_id=tid, nombre="C1")
    db.add(caja)
    db.flush()
    db.add(Pago(tenant_id=tid, caja_id=caja.id, monto=50.0, fecha=date.today(), metodo_pago="efectivo"))
    db.add(Pago(tenant_id=tid, caja_id=caja.id, monto=30.0, fecha=date.today(), metodo_pago="tarjeta"))
    db.commit()

    det = TreasuryService(db).cierre_caja_detallado(caja.id, date.today())
    assert det["total"] == 80.0
    assert det["cantidad"] == 2
    assert det["por_metodo"]["efectivo"] == 50.0
    assert det["por_metodo"]["tarjeta"] == 30.0
