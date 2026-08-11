"""Pruebas de RBAC: expansión de comodines y permisos de rol sembrado."""

from app.domains.rbac.repository import RoleRepository
from app.domains.rbac.service import RBACService


def test_wildcard_module_expansion():
    expanded = set(RBACService._expand(["config:*"]))
    assert expanded == {
        "config:view",
        "config:create",
        "config:edit",
        "config:delete",
        "config:export",
    }


def test_full_wildcard_expansion():
    expanded = set(RBACService._expand(["*:*"]))
    assert len(expanded) == 12 * 5
    assert "treasury:delete" in expanded
    assert "communication:export" in expanded


def test_superadmin_has_full_access(db, make_tenant):
    from app.domains.rbac.service import RBACService

    tenant_id = make_tenant()
    role = RoleRepository(db).get_by_code("super_admin", tenant_id)
    assert role is not None
    codes = {p.code for p in role.permissions}
    # El comodín '*:*' se expande a todos los permisos concretos al sembrar.
    assert len(codes) == 12 * 5
    assert "treasury:delete" in codes
    assert "communication:export" in codes
    # Verificación a través del servicio: super_admin tiene acceso total.
    assert "*:*" in RBACService._expand(["*:*"]) or codes == set(RBACService._expand(["*:*"]))


def test_granted_codes_cover_module_wildcard(db, make_tenant):
    tenant_id = make_tenant()
    svc = RBACService(db)
    role = RoleRepository(db).get_by_code("super_admin", tenant_id)
    granted = {p.code for p in role.permissions}
    expanded = set(svc._expand(["config:delete"]))
    assert expanded.issubset(granted) or "*:*" in granted
