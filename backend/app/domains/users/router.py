from __future__ import annotations

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.core.deps import get_current_user, RequirePermission, get_tenant
from app.domains.users.models import User
from app.domains.users.schemas import UserCreate, UserUpdate, UserOut, UserWithRoles
from app.domains.users.service import UserService
from app.infrastructure.db.session import get_db
from app.common.response import ApiResponse

router = APIRouter(prefix="/users", tags=["Users"])


@router.get("/me", response_model=ApiResponse[UserWithRoles])
def me(user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    svc = UserService(db)
    return ApiResponse(message="Perfil", data=svc.get(user.id))


@router.get("", response_model=ApiResponse[list[UserWithRoles]])
def list_users(
    user: User = Depends(RequirePermission("people:view")),
    db: Session = Depends(get_db),
    _t: int = Depends(get_tenant),
):
    return ApiResponse(message="Usuarios", data=UserService(db).list())


@router.post("", response_model=ApiResponse[UserOut])
def create_user(
    payload: UserCreate,
    user: User = Depends(RequirePermission("people:create")),
    db: Session = Depends(get_db),
    _t: int = Depends(get_tenant),
):
    created = UserService(db).create(payload)
    return ApiResponse(message="Usuario creado", data=created)


@router.get("/{user_id}", response_model=ApiResponse[UserWithRoles])
def get_user(
    user_id: int,
    user: User = Depends(RequirePermission("people:view")),
    db: Session = Depends(get_db),
    _t: int = Depends(get_tenant),
):
    return ApiResponse(message="Usuario", data=UserService(db).get(user_id))


@router.put("/{user_id}", response_model=ApiResponse[UserOut])
def update_user(
    user_id: int,
    payload: UserUpdate,
    user: User = Depends(RequirePermission("people:edit")),
    db: Session = Depends(get_db),
    _t: int = Depends(get_tenant),
):
    return ApiResponse(message="Usuario actualizado", data=UserService(db).update(user_id, payload))
