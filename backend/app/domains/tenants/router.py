from __future__ import annotations

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.core.deps import get_tenant
from app.domains.tenants.schemas import TenantCreate, TenantUpdate, TenantOut
from app.domains.tenants.service import TenantService
from app.domains.rbac.service import RBACService
from app.domains.config.seed import seed_tenant_defaults
from app.domains.users.models import User
from app.domains.users.repository import UserRepository
from app.core.security import hash_password
from app.infrastructure.db.session import get_db
from app.common.response import ApiResponse

router = APIRouter(prefix="/tenants", tags=["Tenants"])


@router.post("", response_model=ApiResponse[TenantOut])
def create_tenant(payload: TenantCreate, db: Session = Depends(get_db)):
    """Onboarding SaaS: crea institución, siembra roles/permisos y admin por defecto."""
    tenant = TenantService(db).create(payload)
    RBACService(db).seed_global_permissions()
    RBACService(db).seed_tenant_roles(tenant.id)

    # Usuario administrador inicial (admin@<subdomain>)
    from app.infrastructure.db.base import current_tenant_id
    from app.domains.rbac.repository import RoleRepository

    current_tenant_id.set(tenant.id)
    admin = User(
        tenant_id=tenant.id,
        username="admin",
        email=f"admin@{payload.subdomain}.educore.pe",
        full_name="Administrador",
        hashed_password=hash_password("Admin123!"),
        is_superuser=True,
    )
    admin.roles = [RoleRepository(db).get_by_code("admin", tenant.id)]
    UserRepository(db).add(admin)
    seed_tenant_defaults(db, tenant.id)
    db.commit()
    return ApiResponse(message="Institución creada. Admin: admin / Admin123!", data=tenant)
