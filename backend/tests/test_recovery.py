"""Pruebas de recuperación de contraseña (token expirable + reset)."""

from fastapi.testclient import TestClient

from app.core.security import verify_password
from app.domains.users.repository import UserRepository
from app.domains.tenants.repository import TenantRepository
from app.infrastructure.db.session import SessionLocal

DEMO_HEADERS = {"X-Tenant-Subdomain": "demo"}


def _user():
    db = SessionLocal()
    try:
        tenant = TenantRepository(db).get_by_subdomain("demo")
        return UserRepository(db).get_by_username("admin", tenant.id)
    finally:
        db.close()


def test_recover_returns_token_for_known_email(client: TestClient):
    r = client.post(
        "/api/auth/recover",
        json={"email": "admin@demo.educore.pe", "tenant_subdomain": "demo"},
        headers=DEMO_HEADERS,
    )
    assert r.status_code == 200
    data = r.json()["data"]
    assert data["token"]
    assert data["expires_in_minutes"] == 30


def test_recover_does_not_leak_existence(client: TestClient):
    # Mismo 200 con token aunque el correo no exista (no filtrar existencia).
    r = client.post(
        "/api/auth/recover",
        json={"email": "no-existe@demo.educore.pe", "tenant_subdomain": "demo"},
        headers=DEMO_HEADERS,
    )
    assert r.status_code == 200
    assert r.json()["data"]["token"]


def test_recover_confirm_resets_password_and_revokes_sessions(client: TestClient):
    r = client.post(
        "/api/auth/recover",
        json={"email": "admin@demo.educore.pe", "tenant_subdomain": "demo"},
        headers=DEMO_HEADERS,
    )
    token = r.json()["data"]["token"]

    # Sesión previa activa (login con la clave actual).
    login = client.post(
        "/api/auth/login",
        json={"username": "admin", "password": "Admin123!"},
        headers=DEMO_HEADERS,
    )
    assert login.status_code == 200
    old_refresh = login.json()["data"]["refresh_token"]
    assert client.post("/api/auth/refresh", json={"refresh_token": old_refresh}).status_code == 200

    # Confirmar el reset con la nueva clave.
    r = client.post(
        "/api/auth/recover/confirm",
        json={"token": token, "new_password": "NuevaClave99!"},
        headers=DEMO_HEADERS,
    )
    assert r.status_code == 200

    # El usuario quedó con la nueva clave.
    user = _user()
    assert verify_password("NuevaClave99!", user.hashed_password)
    assert verify_password("Admin123!", user.hashed_password) is False

    # Las sesiones previas quedaron revocadas (refresh token ya no vale).
    r = client.post("/api/auth/refresh", json={"refresh_token": old_refresh})
    assert r.status_code == 401

    # El token de recuperación es de un solo uso.
    r = client.post(
        "/api/auth/recover/confirm",
        json={"token": token, "new_password": "OtraClave88!"},
        headers=DEMO_HEADERS,
    )
    assert r.status_code == 401

    # Login con la nueva clave funciona; la anterior no.
    assert client.post(
        "/api/auth/login",
        json={"username": "admin", "password": "NuevaClave99!"},
        headers=DEMO_HEADERS,
    ).status_code == 200
    assert client.post(
        "/api/auth/login",
        json={"username": "admin", "password": "Admin123!"},
        headers=DEMO_HEADERS,
    ).status_code == 401

    # Restaurar la clave original para no contaminar el resto de la suite.
    r = client.post(
        "/api/auth/recover",
        json={"email": "admin@demo.educore.pe", "tenant_subdomain": "demo"},
        headers=DEMO_HEADERS,
    )
    restore = r.json()["data"]["token"]
    r = client.post(
        "/api/auth/recover/confirm",
        json={"token": restore, "new_password": "Admin123!"},
        headers=DEMO_HEADERS,
    )
    assert r.status_code == 200


def test_recover_confirm_rejects_weak_password(client: TestClient):
    r = client.post(
        "/api/auth/recover",
        json={"email": "admin@demo.educore.pe", "tenant_subdomain": "demo"},
        headers=DEMO_HEADERS,
    )
    token = r.json()["data"]["token"]
    r = client.post(
        "/api/auth/recover/confirm",
        json={"token": token, "new_password": "corta"},
        headers=DEMO_HEADERS,
    )
    assert r.status_code == 422
