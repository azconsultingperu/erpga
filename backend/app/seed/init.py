"""Inicialización de base de datos y datos semilla (demo SaaS).

Crea las tablas (desarrollo; en producción usar Alembic) y siembra una
institución demo `demo.educore.pe` con roles, permisos y usuario admin.
"""
from __future__ import annotations

from sqlalchemy.orm import Session

from app.infrastructure.db.base import Base
from app.infrastructure.db.session import engine, SessionLocal
from app.domains.tenants.schemas import TenantCreate
from app.domains.tenants.service import TenantService
from app.domains.rbac.service import RBACService
from app.domains.users.models import User
from app.domains.rbac.repository import RoleRepository
from app.domains.users.repository import UserRepository
from app.domains.config.seed import seed_tenant_defaults
from app.core.security import hash_password
from app.infrastructure.db.base import current_tenant_id


def init_db() -> None:
    Base.metadata.create_all(bind=engine)
    db: Session = SessionLocal()
    try:
        if not TenantService(db).repo.get_by_subdomain("demo"):
            tenant = TenantService(db).create(
                TenantCreate(
                    name="Institución Demo EduCore",
                    legal_name="Institución Educativa Demo S.A.C.",
                    subdomain="demo",
                    ruc="20123456789",
                    plan="enterprise",
                )
            )
            RBACService(db).seed_global_permissions()
            RBACService(db).seed_tenant_roles(tenant.id)

            current_tenant_id.set(tenant.id)
            admin = User(
                tenant_id=tenant.id,
                username="admin",
                email="admin@demo.educore.pe",
                full_name="Administrador Demo",
                hashed_password=hash_password("Admin123!"),
                is_superuser=True,
            )
            admin.roles = [RoleRepository(db).get_by_code("admin", tenant.id)]
            UserRepository(db).add(admin)
            seed_tenant_defaults(db, tenant.id)
            db.commit()
            print("[OK] Tenant demo creado. Login: admin / Admin123!")
        else:
            print("[INFO] Tenant demo ya existe.")
    finally:
        db.close()
