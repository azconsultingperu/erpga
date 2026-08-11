"""Servicios de cálculo del módulo Reportes (indicadores / KPIs).

Calcula métricas del tenant a partir de las tablas transaccionales. Útil para
el panel y para los `indicadores` configurables.
"""
from __future__ import annotations

from datetime import date

from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.domains.academic.models import Seccion
from app.domains.attendance.models import AsistenciaEstudiante
from app.domains.evaluation.models import Evaluacion, Nota
from app.domains.library.models import Prestamo
from app.domains.treasury.models import Pago, Pension


class ReportsService:
    def __init__(self, db: Session):
        self.db = db

    def indicadores(self, tenant_id: int) -> dict:
        pensiones_vencidas = self.db.execute(
            select(func.count()).select_from(Pension).where(
                Pension.tenant_id == tenant_id,
                Pension.estado == "pendiente",
                Pension.fecha_vencimiento < date.today(),
            )
        ).scalar() or 0

        libros_prestados = self.db.execute(
            select(func.count()).select_from(Prestamo).where(
                Prestamo.tenant_id == tenant_id, Prestamo.estado == "prestado"
            )
        ).scalar() or 0

        promedio_general = self.db.execute(
            select(func.coalesce(func.avg(Nota.nota), 0.0)).select_from(Nota).where(
                Nota.tenant_id == tenant_id
            )
        ).scalar() or 0.0

        asistencia = self.db.execute(
            select(func.count()).select_from(AsistenciaEstudiante).where(
                AsistenciaEstudiante.tenant_id == tenant_id
            )
        ).scalar() or 0
        asistencia_presente = self.db.execute(
            select(func.count()).select_from(AsistenciaEstudiante).where(
                AsistenciaEstudiante.tenant_id == tenant_id,
                AsistenciaEstudiante.estado.in_(["presente", "justificado"]),
            )
        ).scalar() or 0
        porcentaje_asistencia = round(
            (asistencia_presente / asistencia * 100.0) if asistencia else 0.0, 1
        )

        return {
            "pensiones_vencidas": pensiones_vencidas,
            "libros_prestados": libros_prestados,
            "promedio_general": round(float(promedio_general), 2),
            "porcentaje_asistencia": porcentaje_asistencia,
        }

    def dashboard(self, tenant_id: int) -> dict:
        kpis = self.indicadores(tenant_id)

        estado_filas = self.db.execute(
            select(Pension.estado, func.count()).select_from(Pension).where(
                Pension.tenant_id == tenant_id
            ).group_by(Pension.estado)
        ).all()
        estado_pensiones = {estado: cnt for estado, cnt in estado_filas}

        prom = self.db.execute(
            select(Seccion.nombre, func.avg(Nota.nota)).select_from(Nota)
            .join(Evaluacion, Evaluacion.id == Nota.evaluacion_id)
            .join(Seccion, Seccion.id == Evaluacion.seccion_id)
            .where(Nota.tenant_id == tenant_id)
            .group_by(Seccion.id)
        ).all()
        promedio_por_seccion = [
            {"seccion": nombre, "promedio": round(float(p), 2)} for nombre, p in prom
        ]

        hoy = date.today()
        y, m = hoy.year, hoy.month
        meses = []
        for _ in range(6):
            meses.append((y, m))
            m -= 1
            if m == 0:
                m = 12
                y -= 1
        meses.reverse()
        inicio = date(meses[0][0], meses[0][1], 1)
        pagos = self.db.execute(
            select(Pago.fecha, Pago.monto).select_from(Pago).where(
                Pago.tenant_id == tenant_id, Pago.fecha >= inicio
            )
        ).all()
        pagos_por_mes = {f"{yy}-{mm:02d}": 0.0 for yy, mm in meses}
        for f, monto in pagos:
            key = f"{f.year}-{f.month:02d}"
            if key in pagos_por_mes:
                pagos_por_mes[key] += float(monto)
        pagos_ultimos_6_meses = [
            {"mes": k, "total": round(v, 2)} for k, v in pagos_por_mes.items()
        ]

        recientes = self.db.execute(
            select(Pago.id, Pago.estudiante_id, Pago.concepto_id, Pago.monto, Pago.fecha)
            .where(Pago.tenant_id == tenant_id).order_by(Pago.id.desc()).limit(5)
        ).all()
        movimientos_recientes = [
            {"estudiante_id": e, "concepto_id": c, "monto": round(float(monto), 2),
             "fecha": f.isoformat()}
            for _, e, c, monto, f in recientes
        ]

        return {
            "kpis": kpis,
            "estado_pensiones": estado_pensiones,
            "promedio_por_seccion": promedio_por_seccion,
            "pagos_ultimos_6_meses": pagos_ultimos_6_meses,
            "movimientos_recientes": movimientos_recientes,
        }
