"""Pruebas críticas de aislamiento multi-tenant.

Garantiza que un registro creado en el tenant A no sea visible desde el
tenant B, incluso compartiendo la misma base de datos (shared schema).
"""

from app.common.repository import BaseRepository
from app.domains.config.models import Sede
from app.domains.config.schemas import SedeCreate

SedeRepository = type("SedeRepository", (BaseRepository,), {"model": Sede})


def test_tenant_isolation(db, make_tenant, set_tenant):
    tenant_a = make_tenant()
    tenant_b = make_tenant()

    set_tenant(tenant_a)
    repo = SedeRepository(db)
    sede = Sede(**SedeCreate(codigo="S1", nombre="Sede A").model_dump())
    repo.add(sede)
    repo.commit()

    # Desde el tenant B la sede no debe existir.
    set_tenant(tenant_b)
    assert repo.get(sede.id) is None
    assert repo.list_all() == []

    # Desde el tenant A original sí debe existir.
    set_tenant(tenant_a)
    assert repo.get(sede.id) is not None
    assert len(repo.list_all()) == 1


def test_cross_tenant_query_is_empty(db, make_tenant, set_tenant):
    tenant_a = make_tenant()
    tenant_b = make_tenant()

    set_tenant(tenant_a)
    repo = SedeRepository(db)
    sede = Sede(**SedeCreate(codigo="X1", nombre="Sede X").model_dump())
    repo.add(sede)
    repo.commit()

    set_tenant(tenant_b)
    results = repo.list_all()
    assert all(r.tenant_id == tenant_b for r in results)
    assert len(results) == 0
