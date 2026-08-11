"""Pruebas del endpoint genérico de exportación (CSV/JSON) por entidad."""
import uuid

from fastapi.testclient import TestClient

DEMO_HEADERS = {"X-Tenant-Subdomain": "demo"}


def _token(client: TestClient) -> str:
    r = client.post(
        "/api/auth/login",
        json={"username": "admin", "password": "Admin123!"},
        headers=DEMO_HEADERS,
    )
    return r.json()["data"]["access_token"]


def test_export_requires_auth(client: TestClient):
    r = client.get("/api/config/sedes/export", headers=DEMO_HEADERS)
    assert r.status_code == 401


def test_export_csv_returns_tenant_data(client: TestClient):
    token = _token(client)
    h = {"Authorization": f"Bearer {token}", **DEMO_HEADERS}
    codigo = "EXP" + uuid.uuid4().hex[:8]
    client.post("/api/config/sedes", json={"codigo": codigo, "nombre": "Sede Export"}, headers=h)

    r = client.get("/api/config/sedes/export?format=csv", headers=h)
    assert r.status_code == 200
    assert r.headers["content-type"].startswith("text/csv")
    body = r.text
    assert "codigo" in body
    assert codigo in body


def test_export_json(client: TestClient):
    token = _token(client)
    h = {"Authorization": f"Bearer {token}", **DEMO_HEADERS}
    r = client.get("/api/config/sedes/export?format=json", headers=h)
    assert r.status_code == 200
    assert isinstance(r.json(), list)
    assert any(row.get("codigo") for row in r.json())
