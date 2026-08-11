"""Pruebas de búsqueda genérica en el CRUD (filtro por texto, tenant-scoped)."""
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


def test_search_filters_by_text(client: TestClient):
    token = _token(client)
    h = {"Authorization": f"Bearer {token}", **DEMO_HEADERS}
    base = "BUSQ" + uuid.uuid4().hex[:6]
    client.post("/api/config/sedes", json={"codigo": base + "A", "nombre": "Sede Norte"}, headers=h)
    client.post("/api/config/sedes", json={"codigo": base + "B", "nombre": "Sede Sur"}, headers=h)

    r = client.get(f"/api/config/sedes?q=Norte", headers=h)
    assert r.status_code == 200
    rows = r.json()["data"]
    assert all("Norte" in (row.get("nombre") or "") for row in rows)
    assert all(base in (row.get("codigo") or "") for row in rows)


def test_search_no_match_returns_empty(client: TestClient):
    token = _token(client)
    h = {"Authorization": f"Bearer {token}", **DEMO_HEADERS}
    r = client.get("/api/config/sedes?q=zzz_sin_coincidencias_zzz", headers=h)
    assert r.status_code == 200
    assert r.json()["data"] == []


def test_sort_orders_results(client: TestClient):
    token = _token(client)
    h = {"Authorization": f"Bearer {token}", **DEMO_HEADERS}
    base = "ORD" + uuid.uuid4().hex[:6]
    client.post("/api/config/sedes", json={"codigo": base + "1", "nombre": "Zzz"}, headers=h)
    client.post("/api/config/sedes", json={"codigo": base + "2", "nombre": "Aaa"}, headers=h)

    asc = [x["nombre"] for x in client.get(
        f"/api/config/sedes?q={base}&sort=nombre&order=asc", headers=h).json()["data"]
        if base in x["codigo"]]
    assert asc == sorted(asc)

    desc = [x["nombre"] for x in client.get(
        f"/api/config/sedes?q={base}&sort=nombre&order=desc", headers=h).json()["data"]
        if base in x["codigo"]]
    assert desc == sorted(asc, reverse=True)


def test_pagination_returns_page_and_meta(client: TestClient):
    token = _token(client)
    h = {"Authorization": f"Bearer {token}", **DEMO_HEADERS}
    base = "PAG" + uuid.uuid4().hex[:6]
    for i in range(5):
        client.post("/api/config/sedes", json={"codigo": f"{base}{i}", "nombre": f"Sede {i}"}, headers=h)

    # Sin paginación: meta nulo y se devuelve todo.
    full = client.get(f"/api/config/sedes?q={base}", headers=h).json()
    assert full["meta"] is None
    assert len(full["data"]) == 5

    # Página 1 de tamaño 2.
    p1 = client.get(f"/api/config/sedes?q={base}&page=1&page_size=2", headers=h).json()
    assert p1["meta"] == {"total": 5, "page": 1, "page_size": 2, "pages": 3}
    assert len(p1["data"]) == 2

    # Última página con el remanente.
    p3 = client.get(f"/api/config/sedes?q={base}&page=3&page_size=2", headers=h).json()
    assert len(p3["data"]) == 1

