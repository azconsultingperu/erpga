"""Datos semilla del módulo Configuración por tenant.

Al crear una institución se siembran valores por defecto (turnos, modalidades,
tipos de matrícula, ciclos, un periodo del año actual y sede central) para que
el ERP quede operativo de inmediato.
"""
from __future__ import annotations

from datetime import date, time

from sqlalchemy.orm import Session

from app.domains.config import models


def seed_tenant_defaults(db: Session, tenant_id: int) -> None:
    # Turnos
    if not db.query(models.Turno).filter_by(tenant_id=tenant_id).first():
        db.add_all([
            models.Turno(tenant_id=tenant_id, nombre="Mañana", hora_inicio=time(7, 0), hora_fin=time(13, 0)),
            models.Turno(tenant_id=tenant_id, nombre="Tarde", hora_inicio=time(13, 0), hora_fin=time(19, 0)),
            models.Turno(tenant_id=tenant_id, nombre="Noche", hora_inicio=time(19, 0), hora_fin=time(22, 0)),
        ])

    # Modalidades
    if not db.query(models.Modalidad).filter_by(tenant_id=tenant_id).first():
        db.add_all([
            models.Modalidad(tenant_id=tenant_id, nombre="Presencial"),
            models.Modalidad(tenant_id=tenant_id, nombre="Semipresencial"),
            models.Modalidad(tenant_id=tenant_id, nombre="Virtual"),
        ])

    # Tipos de matrícula
    if not db.query(models.TipoMatricula).filter_by(tenant_id=tenant_id).first():
        db.add_all([
            models.TipoMatricula(tenant_id=tenant_id, nombre="Nueva", descripcion="Primera matrícula"),
            models.TipoMatricula(tenant_id=tenant_id, nombre="Renovación", descripcion="Matrícula posterior"),
            models.TipoMatricula(tenant_id=tenant_id, nombre="Traslado", descripcion="Viene de otra institución"),
            models.TipoMatricula(tenant_id=tenant_id, nombre="Reingreso", descripcion="Retorna tras retiro"),
        ])

    # Ciclos I..VI
    if not db.query(models.Ciclo).filter_by(tenant_id=tenant_id).first():
        db.add_all([models.Ciclo(tenant_id=tenant_id, numero=n, nombre=f"Ciclo {n}") for n in range(1, 7)])

    # Sede central
    if not db.query(models.Sede).filter_by(tenant_id=tenant_id).first():
        db.add(models.Sede(tenant_id=tenant_id, codigo="CENT", nombre="Sede Central"))

    # Periodo del año actual
    year = str(date.today().year)
    if not db.query(models.Periodo).filter_by(tenant_id=tenant_id, nombre=year).first():
        db.add(models.Periodo(
            tenant_id=tenant_id, nombre=year,
            fecha_inicio=date(int(year), 1, 1), fecha_fin=date(int(year), 12, 31),
        ))

    db.commit()
