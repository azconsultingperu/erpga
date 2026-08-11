from __future__ import annotations

from sqlalchemy.orm import Session

from app.domains.tenants.models import Tenant
from app.domains.tenants.repository import TenantRepository
from app.domains.tenants.schemas import TenantCreate, TenantUpdate, TenantOut
from app.core.exceptions import ConflictError, NotFoundError


class TenantService:
    def __init__(self, db: Session):
        self.repo = TenantRepository(db)

    def create(self, data: TenantCreate) -> TenantOut:
        if self.repo.get_by_subdomain(data.subdomain):
            raise ConflictError("El subdominio ya está registrado")
        tenant = Tenant(**data.model_dump())
        tenant = self.repo.add(tenant)
        self.repo.commit()
        return TenantOut.model_validate(tenant)

    def get_by_subdomain(self, subdomain: str) -> Tenant:
        tenant = self.repo.get_by_subdomain(subdomain)
        if not tenant or not tenant.is_active:
            raise NotFoundError("Institución no encontrada o inactiva")
        return tenant

    def update(self, tenant_id: int, data: TenantUpdate) -> TenantOut:
        tenant = self.repo.get_by_id(tenant_id)
        if not tenant:
            raise NotFoundError("Institución no encontrada")
        for field, value in data.model_dump(exclude_unset=True).items():
            setattr(tenant, field, value)
        self.repo.commit()
        return TenantOut.model_validate(tenant)
