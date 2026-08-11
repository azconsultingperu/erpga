"""Configuración de pruebas para EduCore ERP.

Estrategia:
- Se fuerza SQLite en archivo para no depender de PostgreSQL/Redis en CI.
- El esquema se crea con `Base.metadata.create_all` (idéntico al baseline de
  Alembic) y se destruye al final de la sesión.
- Las pruebas de API usan `TestClient` (FastAPI) con el tenant demo sembrado
  por el evento de arranque.
- Las pruebas de capa usan `SessionLocal` directamente.
"""

import os
import uuid

os.environ.setdefault("ENVIRONMENT", "test")
os.environ.setdefault("SECRET_KEY", "test-secret-key-not-for-production")
os.environ.setdefault("JWT_ALGORITHM", "HS256")
os.environ.setdefault("ACCESS_TOKEN_EXPIRE_MINUTES", "15")
os.environ.setdefault("REFRESH_TOKEN_EXPIRE_DAYS", "30")
os.environ.setdefault("DATABASE_URL", "sqlite:///./test_educore.db")
os.environ.setdefault("REDIS_URL", "redis://localhost:6379/0")

import pytest
from fastapi.testclient import TestClient

from app.infrastructure.db.base import Base, current_tenant_id
from app.infrastructure.db.session import SessionLocal, engine
from app.main import app


@pytest.fixture(scope="session", autouse=True)
def _prepare_db():
    Base.metadata.create_all(bind=engine)
    yield
    Base.metadata.drop_all(bind=engine)
    if os.path.exists("./test_educore.db"):
        try:
            os.remove("./test_educore.db")
        except OSError:
            pass


@pytest.fixture
def db():
    session = SessionLocal()
    try:
        yield session
    finally:
        session.close()


@pytest.fixture
def client(_prepare_db):
    with TestClient(app) as c:
        yield c


@pytest.fixture
def make_tenant(db):
    from app.domains.tenants.service import TenantService
    from app.domains.tenants.schemas import TenantCreate
    from app.domains.rbac.service import RBACService

    def _make() -> int:
        subdomain = f"org{uuid.uuid4().hex[:8]}"
        svc = TenantService(db)
        tenant = svc.create(
            TenantCreate(
                name=subdomain,
                legal_name=subdomain,
                subdomain=subdomain,
                ruc="20123456789",
            )
        )
        rbac = RBACService(db)
        rbac.seed_global_permissions()
        rbac.seed_tenant_roles(tenant.id)
        db.commit()
        return tenant.id

    return _make


@pytest.fixture
def set_tenant():
    def _set(tenant_id: int) -> int:
        current_tenant_id.set(tenant_id)
        return tenant_id

    yield _set
    current_tenant_id.set(None)


@pytest.fixture
def make_estudiante(db):
    from datetime import date

    from app.domains.people.models import Estudiante, Persona

    def _make(tenant_id: int) -> int:
        persona = Persona(
            tenant_id=tenant_id,
            tipo="estudiante",
            numero_documento=f"D{uuid.uuid4().hex[:8]}",
            nombres="Est",
            apellidos="Test",
        )
        db.add(persona)
        db.flush()
        estudiante = Estudiante(
            tenant_id=tenant_id,
            persona_id=persona.id,
            codigo_matricula=f"M{uuid.uuid4().hex[:8]}",
            fecha_ingreso=date.today(),
        )
        db.add(estudiante)
        db.commit()
        db.refresh(estudiante)
        return estudiante.id

    return _make


@pytest.fixture
def make_seccion(db):
    from app.domains.academic.models import Seccion

    def _make(tenant_id: int) -> int:
        seccion = Seccion(tenant_id=tenant_id, nombre=f"S{uuid.uuid4().hex[:6]}")
        db.add(seccion)
        db.commit()
        db.refresh(seccion)
        return seccion.id

    return _make
