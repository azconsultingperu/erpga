"""Pruebas de cálculo del módulo Biblioteca (préstamo, multa, disponibilidad)."""
from datetime import date, timedelta

import pytest

from app.domains.library.models import Libro
from app.domains.library.service import (
    LibraryService,
    calcular_multa,
    fecha_devolucion_esperada,
)


def test_calcular_multa_pura():
    base = date(2026, 1, 10)
    assert calcular_multa(base, base) == 0.0
    assert calcular_multa(base, date(2026, 1, 12)) == 2.0
    assert calcular_multa(base, None) == 0.0


def test_prestamo_y_devolucion(db, make_tenant, set_tenant):
    tid = make_tenant()
    set_tenant(tid)

    libro = Libro(tenant_id=tid, titulo="Libro X", ejemplares=1, disponibles=1)
    db.add(libro)
    db.commit()
    db.refresh(libro)

    svc = LibraryService(db)
    hoy = date.today()
    prestamo = svc.prestar(libro, None, hoy)
    assert libro.disponibles == 0
    assert prestamo.fecha_devolucion == fecha_devolucion_esperada(hoy)

    multa = svc.devolver(prestamo, hoy + timedelta(days=10))
    assert multa == 3.0
    assert libro.disponibles == 1


def test_prestamo_sin_disponibles(db, make_tenant, set_tenant):
    tid = make_tenant()
    set_tenant(tid)

    libro = Libro(tenant_id=tid, titulo="Agotado", ejemplares=0, disponibles=0)
    db.add(libro)
    db.commit()
    db.refresh(libro)

    with pytest.raises(ValueError):
        LibraryService(db).prestar(libro, None, date.today())
