"""Pruebas de cálculo del módulo Evaluaciones (promedio ponderado, consolidado)."""
from datetime import date

import pytest
from pydantic import ValidationError

from app.domains.evaluation.models import Evaluacion, Nota
from app.domains.evaluation.schemas import NotaCreate
from app.domains.evaluation.service import EvaluationService


def test_promedio_ponderado_y_consolidado(db, make_tenant, make_seccion, make_estudiante, set_tenant):
    tid = make_tenant()
    sid = make_seccion(tid)
    eid = make_estudiante(tid)
    set_tenant(tid)

    ev1 = Evaluacion(tenant_id=tid, seccion_id=sid, nombre="P1", peso=2, fecha=date.today())
    ev2 = Evaluacion(tenant_id=tid, seccion_id=sid, nombre="P2", peso=1, fecha=date.today())
    db.add_all([ev1, ev2])
    db.flush()
    db.add_all([
        Nota(tenant_id=tid, evaluacion_id=ev1.id, estudiante_id=eid, nota=14.0),
        Nota(tenant_id=tid, evaluacion_id=ev2.id, estudiante_id=eid, nota=20.0),
    ])
    db.commit()

    svc = EvaluationService(db)
    # (14*2 + 20*1) / 3 = 16.0
    assert svc.promedio_ponderado(sid, eid) == 16.0
    cons = svc.consolidado_seccion(sid)
    assert len(cons) == 1
    assert cons[0]["promedio"] == 16.0


def test_promedio_sin_notas(db, make_tenant, make_seccion, make_estudiante, set_tenant):
    tid = make_tenant()
    sid = make_seccion(tid)
    eid = make_estudiante(tid)
    set_tenant(tid)
    db.add(Evaluacion(tenant_id=tid, seccion_id=sid, nombre="P1", peso=1, fecha=date.today()))
    db.commit()
    assert EvaluationService(db).promedio_ponderado(sid, eid) == 0.0


def test_nota_fuera_de_rango_rechazada():
    with pytest.raises(ValidationError):
        NotaCreate(evaluacion_id=1, estudiante_id=1, nota=25)
    assert NotaCreate(evaluacion_id=1, estudiante_id=1, nota=18).nota == 18
