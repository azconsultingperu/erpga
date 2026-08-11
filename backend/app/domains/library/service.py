"""Servicios de cálculo del módulo Biblioteca.

Controla disponibilidad de ejemplares, registra préstamos (con fecha de
devolución esperada) y calcula multas por retraso al devolver.
"""
from __future__ import annotations

from datetime import date, timedelta
from typing import Optional

from sqlalchemy.orm import Session

from app.domains.library.models import Libro, Multa, Prestamo
from app.infrastructure.db.base import current_tenant_id

DIAS_PRESTAMO = 7
MULTA_DIARIA = 1.0


def fecha_devolucion_esperada(fecha_prestamo: date, dias: int = DIAS_PRESTAMO) -> date:
    return fecha_prestamo + timedelta(days=dias)


def calcular_multa(
    fecha_esperada: date, fecha_devuelto: Optional[date], monto_diario: float = MULTA_DIARIA
) -> float:
    """Multa = días de retraso * monto diario. 0 si devolvió a tiempo."""
    if fecha_devuelto is None or fecha_devuelto <= fecha_esperada:
        return 0.0
    dias = (fecha_devuelto - fecha_esperada).days
    return round(dias * monto_diario, 2)


class LibraryService:
    def __init__(self, db: Session):
        self.db = db

    def esta_disponible(self, libro: Libro) -> bool:
        return libro.disponibles > 0

    def prestar(
        self,
        libro: Libro,
        estudiante_id: Optional[int],
        fecha_prestamo: Optional[date] = None,
    ) -> Prestamo:
        if libro.disponibles <= 0:
            raise ValueError("No hay ejemplares disponibles para préstamo")
        fecha_prestamo = fecha_prestamo or date.today()
        prestamo = Prestamo(
            libro_id=libro.id,
            estudiante_id=estudiante_id,
            fecha_prestamo=fecha_prestamo,
            fecha_devolucion=fecha_devolucion_esperada(fecha_prestamo),
            estado="prestado",
            tenant_id=current_tenant_id.get(),
        )
        libro.disponibles -= 1
        self.db.add(prestamo)
        self.db.flush()
        return prestamo

    def devolver(self, prestamo: Prestamo, fecha_devuelto: Optional[date] = None) -> float:
        fecha_devuelto = fecha_devuelto or date.today()
        prestamo.fecha_devuelto = fecha_devuelto
        prestamo.estado = "devuelto"
        multa_monto = calcular_multa(prestamo.fecha_devolucion, fecha_devuelto)
        if multa_monto > 0:
            multa = Multa(
                prestamo_id=prestamo.id,
                monto=multa_monto,
                pagado=False,
                fecha=fecha_devuelto,
                tenant_id=current_tenant_id.get(),
            )
            self.db.add(multa)
        libro = self.db.get(Libro, prestamo.libro_id)
        if libro is not None:
            libro.disponibles += 1
        self.db.flush()
        return multa_monto
