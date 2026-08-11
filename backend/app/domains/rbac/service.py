"""Catálogo de permisos y roles por defecto (RBAC).

Justificación: definir permisos granularmente por módulo permite un control
de acceso fino y auditable. Los roles por defecto cubren los tipos de usuario
solicitados. Se siembran al crear una institución (tenant).
"""
from __future__ import annotations

from sqlalchemy.orm import Session

from app.domains.rbac.models import Permission, Role
from app.domains.rbac.repository import PermissionRepository, RoleRepository

MODULES = [
    "security", "config", "people", "admission", "enrollment",
    "academic", "evaluation", "attendance", "treasury", "library",
    "reports", "communication",
]

# Acciones estándar por módulo
ACTIONS = ["view", "create", "edit", "delete", "export"]

PERMISSION_CATALOG: list[dict] = [
    {"code": f"{m}:{a}", "module": m, "description": f"{a.title()} en módulo {m}"}
    for m in MODULES
    for a in ACTIONS
]

# Roles por defecto -> permisos (wildcard '*' = todos del módulo)
DEFAULT_ROLES: list[dict] = [
    {
        "name": "Super Administrador",
        "code": "super_admin",
        "is_system": True,
        "permissions": ["*:*"],
    },
    {
        "name": "Administrador",
        "code": "admin",
        "permissions": ["*:*"],
    },
    {
        "name": "Director",
        "code": "director",
        "permissions": ["reports:view", "academic:view", "treasury:view", "people:view"],
    },
    {
        "name": "Secretaria Académica",
        "code": "secretary",
        "permissions": [
            "admission:*", "enrollment:*", "academic:*", "people:view", "people:create", "people:edit"
        ],
    },
    {
        "name": "Tesorería",
        "code": "treasury",
        "permissions": ["treasury:*", "reports:view"],
    },
    {
        "name": "Docente",
        "code": "teacher",
        "permissions": ["academic:view", "evaluation:*", "attendance:*", "people:view"],
    },
    {
        "name": "Tutor",
        "code": "tutor",
        "permissions": ["people:view", "academic:view", "attendance:view"],
    },
    {
        "name": "Estudiante",
        "code": "student",
        "permissions": ["academic:view", "evaluation:view", "reports:view"],
    },
    {
        "name": "Padre",
        "code": "parent",
        "permissions": ["academic:view", "evaluation:view", "reports:view"],
    },
    {
        "name": "Invitado",
        "code": "guest",
        "permissions": ["reports:view"],
    },
]


class RBACService:
    def __init__(self, db: Session):
        self.db = db
        self.perm_repo = PermissionRepository(db)
        self.role_repo = RoleRepository(db)

    def seed_global_permissions(self) -> None:
        existing = {p.code for p in self.perm_repo.list_all()}
        for item in PERMISSION_CATALOG:
            if item["code"] not in existing:
                self.db.add(Permission(**item))
        self.db.commit()

    def seed_tenant_roles(self, tenant_id: int) -> None:
        for role_def in DEFAULT_ROLES:
            if self.role_repo.get_by_code(role_def["code"], tenant_id):
                continue
            codes = self._expand(role_def["permissions"])
            role = Role(
                tenant_id=tenant_id,
                name=role_def["name"],
                code=role_def["code"],
                is_system=role_def.get("is_system", False),
            )
            self.role_repo.create_role(role, codes)
        self.db.commit()

    @staticmethod
    def _expand(wildcards: list[str]) -> list[str]:
        perms = [p["code"] for p in PERMISSION_CATALOG]
        result = set()
        for w in wildcards:
            if w == "*:*":
                result.update(perms)
            elif w.endswith(":*"):
                mod = w.split(":")[0]
                result.update(p for p in perms if p.startswith(f"{mod}:"))
            else:
                result.add(w)
        return list(result)
