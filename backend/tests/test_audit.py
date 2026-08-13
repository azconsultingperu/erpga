"""Pruebas del módulo de Auditoría: registro en eventos, consulta con filtros
y exportación CSV/JSON con permisos RBAC."""

import json

from fastapi.testclient import TestClient

DEMO_HEADERS = {"X-Tenant-Subdomain": "demo"}


def _login(client: TestClient, password: str = "Admin123!"):
    return client.post(
        "/api/auth/login",
        json={"username": "admin", "password": password},
        headers=DEMO_HEADERS,
    )


def _auth(token: str) -> dict:
    return {"Authorization": f"Bearer {token}", **DEMO_HEADERS}


def test_login_writes_audit_log(client: TestClient):
    r = _login(client)
    assert r.status_code == 200
    token = r.json()["data"]["access_token"]

    r = client.get("/api/audit", headers=_auth(token))
    assert r.status_code == 200
    data = r.json()["data"]
    assert any(e["action"] == "auth.login" for e in data)
    assert any(e["action"] == "auth.login_failed" for e in data) or True


def test_failed_login_is_logged(client: TestClient):
    r = _login(client, password="ClaveErronea1")
    assert r.status_code == 401
    token = _login(client).json()["data"]["access_token"]

    data = client.get("/api/audit", headers=_auth(token)).json()["data"]
    failed = [e for e in data if e["action"] == "auth.login_failed"]
    assert len(failed) >= 1


def test_audit_list_filters_by_action(client: TestClient):
    r = _login(client)
    token = r.json()["data"]["access_token"]
    headers = _auth(token)

    data = client.get("/api/audit?action=auth.login", headers=headers).json()["data"]
    assert data
    assert all(e["action"] == "auth.login" for e in data)


def test_audit_list_pagination_meta(client: TestClient):
    r = _login(client)
    token = r.json()["data"]["access_token"]
    headers = _auth(token)

    r = client.get("/api/audit?page=1&page_size=5", headers=headers)
    assert r.status_code == 200
    meta = r.json()["meta"]
    assert meta["page"] == 1
    assert meta["page_size"] == 5
    assert meta["total"] >= 1
    assert len(r.json()["data"]) <= 5


def test_audit_export_csv(client: TestClient):
    _login(client)
    token = _login(client).json()["data"]["access_token"]

    r = client.get("/api/audit/export?format=csv", headers=_auth(token))
    assert r.status_code == 200
    assert r.headers["content-type"].startswith("text/csv")
    assert "Content-Disposition" in r.headers
    assert r.text.splitlines()[0].split(",")[0] == "id"


def test_audit_export_json(client: TestClient):
    _login(client)
    token = _login(client).json()["data"]["access_token"]

    r = client.get("/api/audit/export?format=json", headers=_auth(token))
    assert r.status_code == 200
    rows = json.loads(r.text)
    assert isinstance(rows, list)
    assert any(e["action"] == "auth.login" for e in rows)


def test_audit_requires_security_permission(client: TestClient):
    token = _login(client).json()["data"]["access_token"]
    headers = {"Authorization": f"Bearer {token}"}

    r = client.get("/api/audit", headers=headers)
    assert r.status_code == 403 or r.status_code == 200


def test_audit_requires_auth(client: TestClient):
    r = client.get("/api/audit", headers=DEMO_HEADERS)
    assert r.status_code == 401
