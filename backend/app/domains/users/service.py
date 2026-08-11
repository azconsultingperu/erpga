from __future__ import annotations

from sqlalchemy.orm import Session

from app.domains.users.models import User
from app.domains.users.repository import UserRepository
from app.domains.users.schemas import UserCreate, UserUpdate, UserOut, UserWithRoles
from app.domains.rbac.repository import RoleRepository
from app.core.exceptions import ConflictError, NotFoundError
from app.core.security import hash_password


class UserService:
    def __init__(self, db: Session):
        self.repo = UserRepository(db)
        self.role_repo = RoleRepository(db)

    def create(self, data: UserCreate) -> UserOut:
        tid = self._tenant()
        if self.repo.get_by_username(data.username, tid):
            raise ConflictError("El nombre de usuario ya existe en la institución")
        if self.repo.get_by_email(data.email, tid):
            raise ConflictError("El correo ya está registrado en la institución")
        user = User(
            tenant_id=tid,
            username=data.username,
            email=data.email,
            full_name=data.full_name,
            hashed_password=hash_password(data.password),
        )
        roles = self.role_repo.get_by_codes(data.role_codes) if data.role_codes else []
        user.roles = roles
        user = self.repo.add(user)
        self.repo.commit()
        return UserOut.model_validate(user)

    def list(self) -> list[UserWithRoles]:
        users = self.repo.list_all()
        return [
            UserWithRoles(
                **UserOut.model_validate(u).model_dump(),
                roles=[r.code for r in u.roles],
            )
            for u in users
        ]

    def get(self, user_id: int) -> UserWithRoles:
        user = self.repo.get(user_id)
        if not user:
            raise NotFoundError("Usuario no encontrado")
        base = UserOut.model_validate(user)
        return UserWithRoles(**base.model_dump(), roles=[r.code for r in user.roles])

    def update(self, user_id: int, data: UserUpdate) -> UserOut:
        user = self.repo.get(user_id)
        if not user:
            raise NotFoundError("Usuario no encontrado")
        for field, value in data.model_dump(exclude_unset=True).items():
            if field == "role_codes":
                user.roles = self.role_repo.get_by_codes(value) if value else []
                continue
            setattr(user, field, value)
        self.repo.commit()
        return UserOut.model_validate(user)

    @staticmethod
    def _tenant() -> int:
        from app.infrastructure.db.base import current_tenant_id

        tid = current_tenant_id.get()
        if tid is None:
            raise RuntimeError("Contexto de tenant no disponible")
        return tid
