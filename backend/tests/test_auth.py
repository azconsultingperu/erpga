"""Pruebas de autenticación y control de acceso HTTP."""

from fastapi.testclient import TestClient


DEMO_HEADERS = {"X-Tenant-Subdomain": "demo"}


def _login(client: TestClient, password: str) -> int:
    r = client.post(
        "/api/auth/login",
        json={"username": "admin", "password": password},
        headers=DEMO_HEADERS,
    )
    return r.status_code, r


def test_login_success(client: TestClient):
    status, r = _login(client, "Admin123!")
    assert status == 200
    data = r.json()["data"]
    assert data["access_token"]
    assert data["refresh_token"]
    assert data["expires_in"] > 0


def test_login_wrong_password(client: TestClient):
    status, _ = _login(client, "wrong-password")
    assert status == 401


def test_protected_endpoint_requires_token(client: TestClient):
    r = client.get("/api/config/sedes")
    assert r.status_code == 401


def test_me_with_token(client: TestClient):
    _, r = _login(client, "Admin123!")
    token = r.json()["data"]["access_token"]
    r = client.get("/api/users/me", headers={"Authorization": f"Bearer {token}"})
    assert r.status_code == 200
    assert r.json()["data"]["username"] == "admin"
