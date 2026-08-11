from __future__ import annotations

from typing import List, Optional

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.domains.rbac.models import Permission, Role, role_permission
from app.common.repository import BaseRepository


class PermissionRepository(BaseRepository):
    model = Permission

    def __init__(self, db: Session):
        super().__init__(db)

    def list_all(self) -> List[Permission]:
        return list(self.db.execute(select(Permission)).scalars().all())

    def get_by_codes(self, codes: List[str]) -> List[Permission]:
        return list(
            self.db.execute(select(Permission).where(Permission.code.in_(codes))).scalars().all()
        )


class RoleRepository(BaseRepository):
    model = Role

    def __init__(self, db: Session):
        super().__init__(db)

    def get_by_code(self, code: str, tenant_id: int) -> Optional[Role]:
        return self.db.execute(
            select(Role).where(Role.tenant_id == tenant_id, Role.code == code)
        ).scalar_one_or_none()

    def create_role(self, role: Role, permission_codes: List[str]) -> Role:
        perms = PermissionRepository(self.db).get_by_codes(permission_codes)
        role.permissions = perms
        self.db.add(role)
        self.db.flush()
        return role
