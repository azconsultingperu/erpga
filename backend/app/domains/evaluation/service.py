"""Servicios de cálculo del módulo Evaluaciones.

El promedio es ponderado por el `peso` de cada evaluación. Esto es el núcleo
académico del ERP: transforma las notas almacenadas en consolidados útiles.
"""
from __future__ import annotations

from sqlalchemy import distinct, select
from sqlalchemy.orm import Session

from app.domains.evaluation.models import Evaluacion, Nota

NOTA_MIN = 0.0
NOTA_MAX = 20.0


class EvaluationService:
    def __init__(self, db: Session):
        self.db = db

    def _evaluaciones_seccion(self, seccion_id: int) -> list[Evaluacion]:
        return list(
            self.db.execute(
                select(Evaluacion).where(
                    Evaluacion.seccion_id == seccion_id, Evaluacion.is_active.is_(True)
                )
            ).scalars().all()
        )

    def promedio_ponderado(self, seccion_id: int, estudiante_id: int) -> float:
        """Promedio ponderado de un estudiante en una sección.

        Σ(peso_i * nota_i) / Σ(peso_i). Si no hay notas ponderadas -> 0.0.
        """
        evaluaciones = self._evaluaciones_seccion(seccion_id)
        num = 0.0
        den = 0.0
        for ev in evaluaciones:
            nota = self.db.execute(
                select(Nota).where(
                    Nota.evaluacion_id == ev.id, Nota.estudiante_id == estudiante_id
                )
            ).scalar_one_or_none()
            if nota is not None:
                num += ev.peso * nota.nota
                den += ev.peso
        if den == 0:
            return 0.0
        return round(num / den, 2)

    def consolidado_seccion(self, seccion_id: int) -> list[dict]:
        """Promedio ponderado por estudiante para toda la sección."""
        subq = select(Evaluacion.id).where(Evaluacion.seccion_id == seccion_id)
        estudiantes = self.db.execute(
            select(distinct(Nota.estudiante_id)).where(Nota.evaluacion_id.in_(subq))
        ).scalars().all()
        return [
            {
                "estudiante_id": eid,
                "promedio": self.promedio_ponderado(seccion_id, eid),
            }
            for eid in estudiantes
        ]
