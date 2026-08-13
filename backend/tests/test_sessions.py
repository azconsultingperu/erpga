"""Pruebas de gestión de sesiones activas (listar, revocar, cerrar otras)."""

from fastapi.testclient import TestClient

from app.core.security import decode_token

DEMO_HEADERS = {"X-Tenant-Subdomain": "demo"}


def _login(client: TestClient, password: str = "Admin123!"):
    return client.post(
        "/api/auth/login",
        json={"username": "admin", "password": password},
        headers=DEMO_HEADERS,
    )


def _jti(refresh_token: str) -> str:
    return decode_token(refresh_token).get("jti")


def test_list_sessions_returns_active(client: TestClient):
    r = _login(client)
    token = r.json()["data"]["access_token"]
    auth = {"Authorization": f"Bearer {token}", **DEMO_HEADERS}
    r = client.get("/api/auth/sessions", headers=auth)
    assert r.status_code == 200
    sessions = r.json()["data"]
    assert isinstance(sessions, list)
    assert len(sessions) >= 1
    session = sessions[0]
    assert session["jti"]
    assert "login_at" in session


def test_revoke_session_invalidates_refresh(client: TestClient):
    r = _login(client)
    token = r.json()["data"]["access_token"]
    refresh = r.json()["data"]["refresh_token"]
    target = _jti(refresh)
    auth = {"Authorization": f"Bearer {token}", **DEMO_HEADERS}

    # El jti de la sesión actual está en la lista de sesiones activas.
    sessions = client.get("/api/auth/sessions", headers=auth).json()["data"]
    assert any(s["jti"] == target for s in sessions)

    r = client.delete(f"/api/auth/sessions/{target}", headers=auth)
    assert r.status_code == 200

    # El refresh token correspondiente ya no vale.
    r = client.post("/api/auth/refresh", json={"refresh_token": refresh})
    assert r.status_code == 401


def test_revoke_others_keeps_current(client: TestClient):
    r = _login(client)
    token = r.json()["data"]["access_token"]
    refresh1 = r.json()["data"]["refresh_token"]
    jti1 = _jti(refresh1)
    auth = {"Authorization": f"Bearer {token}", **DEMO_HEADERS}

    # Segunda sesión (otro login).
    r2 = _login(client)
    token2 = r2.json()["data"]["access_token"]
    refresh2 = r2.json()["data"]["refresh_token"]
    auth2 = {"Authorization": f"Bearer {token2}", **DEMO_HEADERS}

    r = client.post(
        "/api/auth/sessions/revoke-others",
        json={"keep_jti": jti1},
        headers=auth2,
    )
    assert r.status_code == 200
    assert r.json()["data"]["revoked"] >= 1

    # La sesión 2 (la del segundo login, no la actual) quedó revocada.
    r = client.post("/api/auth/refresh", json={"refresh_token": refresh2})
    assert r.status_code == 401

    # La sesión 1 (la actual) sigue viva.
    r = client.get("/api/users/me", headers=auth)
    assert r.status_code == 200
    assert client.post("/api/auth/refresh", json={"refresh_token": refresh1}).status_code == 200
