from __future__ import annotations

from typing import Optional

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.domains.tenants.models import Tenant
from app.common.repository import BaseRepository


class TenantRepository(BaseRepository):
    model = Tenant

    def __init__(self, db: Session):
        super().__init__(db)

    def get_by_subdomain(self, subdomain: str) -> Optional[Tenant]:
        return self.db.execute(
            select(Tenant).where(Tenant.subdomain == subdomain)
        ).scalar_one_or_none()

    def get_by_id(self, tenant_id: int) -> Optional[Tenant]:
        return self.db.get(Tenant, tenant_id)
