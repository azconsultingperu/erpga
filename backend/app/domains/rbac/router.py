from __future__ import annotations

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.core.deps import get_current_user, RequirePermission, get_tenant
from app.domains.rbac.repository import PermissionRepository, RoleRepository
from app.domains.rbac.schemas import RoleCreate, RoleUpdate, RoleOut, PermissionOut
from app.domains.rbac.models import Role
from app.domains.rbac.service import RBACService
from app.infrastructure.db.session import get_db
from app.common.response import ApiResponse

router = APIRouter(prefix="/rbac", tags=["RBAC"])


@router.get("/permissions", response_model=ApiResponse[list[PermissionOut]])
def list_permissions(
    _: object = Depends(RequirePermission("security:view")),
    db: Session = Depends(get_db),
):
    perms = PermissionRepository(db).list_all()
    return ApiResponse(message="Permisos", data=[PermissionOut.model_validate(p) for p in perms])


@router.get("/roles", response_model=ApiResponse[list[RoleOut]])
def list_roles(
    _: object = Depends(RequirePermission("security:view")),
    db: Session = Depends(get_db),
    _t: int = Depends(get_tenant),
):
    roles = RoleRepository(db).list_all()
    return ApiResponse(message="Roles", data=[RoleOut.model_validate(r) for r in roles])


@router.post("/roles", response_model=ApiResponse[RoleOut])
def create_role(
    payload: RoleCreate,
    _: object = Depends(RequirePermission("security:create")),
    db: Session = Depends(get_db),
    _t: int = Depends(get_tenant),
):
    from app.infrastructure.db.base import current_tenant_id

    role = Role(tenant_id=current_tenant_id.get(), name=payload.name, code=payload.code)
    RoleRepository(db).create_role(role, payload.permission_codes)
    db.commit()
    return ApiResponse(message="Rol creado", data=RoleOut.model_validate(role))


@router.put("/roles/{role_id}", response_model=ApiResponse[RoleOut])
def update_role(
    role_id: int,
    payload: RoleUpdate,
    _: object = Depends(RequirePermission("security:edit")),
    db: Session = Depends(get_db),
    _t: int = Depends(get_tenant),
):
    role = db.get(Role, role_id)
    if payload.name is not None:
        role.name = payload.name
    if payload.is_active is not None:
        role.is_active = payload.is_active
    if payload.permission_codes is not None:
        role.permissions = PermissionRepository(db).get_by_codes(payload.permission_codes)
    db.commit()
    return ApiResponse(message="Rol actualizado", data=RoleOut.model_validate(role))
