"""Pruebas de cálculo del módulo Reportes (indicadores / KPIs)."""
from datetime import date, timedelta

from app.domains.attendance.models import AsistenciaEstudiante
from app.domains.evaluation.models import Evaluacion, Nota
from app.domains.library.models import Libro, Prestamo
from app.domains.reports.service import ReportsService
from app.domains.treasury.models import Pago, Pension


def test_indicadores(db, make_tenant, make_estudiante, make_seccion, set_tenant):
    tid = make_tenant()
    eid = make_estudiante(tid)
    sid = make_seccion(tid)
    set_tenant(tid)

    libro = Libro(tenant_id=tid, titulo="Libro", ejemplares=1, disponibles=1)
    db.add(libro)
    db.flush()

    ev = Evaluacion(tenant_id=tid, seccion_id=sid, nombre="E", peso=1, fecha=date.today())
    db.add(ev)
    db.flush()

    db.add(Nota(tenant_id=tid, evaluacion_id=ev.id, estudiante_id=eid, nota=15.0))
    db.add(Pension(tenant_id=tid, estudiante_id=eid, monto=100.0,
                   fecha_vencimiento=date.today() - timedelta(days=5), estado="pendiente"))
    db.add(Prestamo(tenant_id=tid, libro_id=libro.id, estudiante_id=eid,
                    fecha_prestamo=date.today(), estado="prestado"))
    db.add(AsistenciaEstudiante(tenant_id=tid, estudiante_id=eid, seccion_id=sid,
                                fecha=date.today(), estado="presente"))
    db.add(AsistenciaEstudiante(tenant_id=tid, estudiante_id=eid, seccion_id=sid,
                                fecha=date.today(), estado="falta"))
    db.commit()

    ind = ReportsService(db).indicadores(tid)
    assert ind["pensiones_vencidas"] == 1
    assert ind["libros_prestados"] == 1
    assert ind["promedio_general"] == 15.0
    assert ind["porcentaje_asistencia"] == 50.0


def test_dashboard(db, make_tenant, make_estudiante, make_seccion, set_tenant):
    tid = make_tenant()
    eid = make_estudiante(tid)
    sid = make_seccion(tid)
    set_tenant(tid)

    libro = Libro(tenant_id=tid, titulo="Libro", ejemplares=1, disponibles=1)
    db.add(libro)
    db.flush()

    ev = Evaluacion(tenant_id=tid, seccion_id=sid, nombre="E", peso=1, fecha=date.today())
    db.add(ev)
    db.flush()

    db.add(Nota(tenant_id=tid, evaluacion_id=ev.id, estudiante_id=eid, nota=18.0))
    db.add(Pension(tenant_id=tid, estudiante_id=eid, monto=100.0,
                   fecha_vencimiento=date.today() - timedelta(days=5), estado="pendiente"))
    db.add(Prestamo(tenant_id=tid, libro_id=libro.id, estudiante_id=eid,
                    fecha_prestamo=date.today(), estado="prestado"))
    db.add(AsistenciaEstudiante(tenant_id=tid, estudiante_id=eid, seccion_id=sid,
                                fecha=date.today(), estado="presente"))
    db.add(Pago(tenant_id=tid, estudiante_id=eid, monto=120.0, fecha=date.today(), metodo_pago="efectivo"))
    db.commit()

    dash = ReportsService(db).dashboard(tid)
    assert "kpis" in dash
    assert dash["estado_pensiones"].get("pendiente", 0) >= 1
    assert any(s["seccion"] and s["promedio"] == 18.0 for s in dash["promedio_por_seccion"])
    assert len(dash["pagos_ultimos_6_meses"]) == 6
    assert len(dash["movimientos_recientes"]) >= 1
