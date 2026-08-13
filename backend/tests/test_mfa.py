"""Pruebas del flujo MFA (TOTP) y de la verificación estricta de tenant."""

import time

from fastapi.testclient import TestClient

from app.core.security import _totp_code, generate_mfa_secret
from app.domains.users.repository import UserRepository

DEMO_HEADERS = {"X-Tenant-Subdomain": "demo"}


def _login(client: TestClient, password: str = "Admin123!"):
    r = client.post(
        "/api/auth/login",
        json={"username": "admin", "password": password},
        headers=DEMO_HEADERS,
    )
    return r


def _code_for(secret: str) -> str:
    return _totp_code(secret, int(time.time()) // 30)


def test_totp_helpers():
    secret = generate_mfa_secret()
    assert len(secret) >= 32
    code = _totp_code(secret, int(time.time()) // 30)
    assert len(code) == 6 and code.isdigit()


def test_mfa_setup_returns_secret(client: TestClient):
    r = _login(client)
    token = r.json()["data"]["access_token"]
    r = client.post("/api/auth/mfa/setup", headers={"Authorization": f"Bearer {token}", **DEMO_HEADERS})
    assert r.status_code == 200
    data = r.json()["data"]
    assert data["secret"]
    assert "otpauth://totp/" in data["otpauth_url"]


def test_mfa_enable_and_login_two_step(client: TestClient):
    # El admin demo no tiene 2FA activo por defecto.
    r = _login(client)
    assert r.json()["data"]["mfa_required"] is False

    # Setup y activación.
    token = r.json()["data"]["access_token"]
    auth = {"Authorization": f"Bearer {token}", **DEMO_HEADERS}
    secret = client.post("/api/auth/mfa/setup", headers=auth).json()["data"]["secret"]

    code = _code_for(secret)
    r = client.post("/api/auth/mfa/enable", headers=auth, json={"code": code})
    assert r.status_code == 200

    # Ahora el login exige el segundo paso.
    r = _login(client)
    body = r.json()["data"]
    assert body["mfa_required"] is True
    assert body["mfa_token"]
    assert body["access_token"] is None

    # Segundo paso con código inválido -> 401.
    r = client.post(
        "/api/auth/mfa/verify",
        json={"mfa_token": body["mfa_token"], "code": "000000"},
        headers=DEMO_HEADERS,
    )
    assert r.status_code == 401

    # Segundo paso con código válido -> tokens finales.
    r = client.post(
        "/api/auth/mfa/verify",
        json={"mfa_token": body["mfa_token"], "code": code},
        headers=DEMO_HEADERS,
    )
    assert r.status_code == 200
    final = r.json()["data"]
    assert final["access_token"] and final["refresh_token"]

    # Desactivar de nuevo para no dejar el tenant demo con 2FA forzado.
    r = client.post(
        "/api/auth/mfa/disable",
        headers={"Authorization": f"Bearer {final['access_token']}", **DEMO_HEADERS},
        json={"code": code},
    )
    assert r.status_code == 200


def test_mfa_verify_rejects_malformed_token(client: TestClient):
    """Un mfa_token no firmado (o malformado) debe dar 401, no 500."""
    r = client.post(
        "/api/auth/mfa/verify",
        json={"mfa_token": "not-a-valid-jwt", "code": "000000"},
        headers=DEMO_HEADERS,
    )
    assert r.status_code == 401


def test_mfa_token_single_use(client: TestClient):
    """El segundo paso (mfa_token + código) no debe ser reutilizable."""
    r = _login(client)
    token = r.json()["data"]["access_token"]
    auth = {"Authorization": f"Bearer {token}", **DEMO_HEADERS}
    secret = client.post("/api/auth/mfa/setup", headers=auth).json()["data"]["secret"]
    code = _code_for(secret)
    assert client.post("/api/auth/mfa/enable", headers=auth, json={"code": code}).status_code == 200

    r = _login(client)
    mfa_token = r.json()["data"]["mfa_token"]

    assert client.post(
        "/api/auth/mfa/verify",
        json={"mfa_token": mfa_token, "code": code},
        headers=DEMO_HEADERS,
    ).status_code == 200

    r = client.post(
        "/api/auth/mfa/verify",
        json={"mfa_token": mfa_token, "code": code},
        headers=DEMO_HEADERS,
    )
    assert r.status_code == 401

    # Limpieza: volver a dejar el tenant demo sin 2FA forzado.
    r = _login(client)
    mfa_token2 = r.json()["data"]["mfa_token"]
    r = client.post(
        "/api/auth/mfa/verify",
        json={"mfa_token": mfa_token2, "code": code},
        headers=DEMO_HEADERS,
    )
    assert r.status_code == 200
    final_token = r.json()["data"]["access_token"]
    assert client.post(
        "/api/auth/mfa/disable",
        headers={"Authorization": f"Bearer {final_token}", **DEMO_HEADERS},
        json={"code": code},
    ).status_code == 200


def test_tenant_token_mismatch_rejected(client: TestClient):
    """Un token emitido para el tenant demo no debe valer para otro tenant."""
    r = _login(client)
    token = r.json()["data"]["access_token"]

    # Crear un tenant real distinto al demo.
    subdomain = f"otro{int(time.time() * 1000) % 1000000}"
    r = client.post(
        "/api/tenants",
        json={
            "name": "Otro Colegio",
            "legal_name": "Otro Colegio S.A.C.",
            "subdomain": subdomain,
            "ruc": "20123456789",
        },
    )
    assert r.status_code == 200

    # Token de demo usado contra el tenant "otro..." -> 403 (no pertenece).
    r = client.get(
        "/api/users/me",
        headers={"Authorization": f"Bearer {token}", "X-Tenant-Subdomain": subdomain},
    )
    assert r.status_code == 403

    # Token de demo contra un tenant inexistente -> 404 (tenancy, no auth).
    r = client.get(
        "/api/users/me",
        headers={"Authorization": f"Bearer {token}", "X-Tenant-Subdomain": "no-existe-xyz"},
    )
    assert r.status_code == 404


def test_mfa_disable_requires_valid_code(client: TestClient):
    r = _login(client)
    token = r.json()["data"]["access_token"]
    auth = {"Authorization": f"Bearer {token}", **DEMO_HEADERS}
    secret = client.post("/api/auth/mfa/setup", headers=auth).json()["data"]["secret"]
    client.post("/api/auth/mfa/enable", headers=auth, json={"code": _code_for(secret)})

    r = client.post("/api/auth/mfa/disable", headers=auth, json={"code": "000000"})
    assert r.status_code == 401

    r = client.post("/api/auth/mfa/disable", headers=auth, json={"code": _code_for(secret)})
    assert r.status_code == 200

    # El usuario quedó con 2FA inactivo y sin secreto en la BD.
    from app.domains.users.repository import UserRepository
    from app.domains.tenants.repository import TenantRepository
    from app.infrastructure.db.session import SessionLocal

    db = SessionLocal()
    try:
        tenant = TenantRepository(db).get_by_subdomain("demo")
        user = UserRepository(db).get_by_username("admin", tenant.id)
        assert user.mfa_enabled is False
        assert user.mfa_secret is None
    finally:
        db.close()
