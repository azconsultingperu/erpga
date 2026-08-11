"""Pruebas de envío del módulo Comunicación (proveedor mock)."""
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


def test_enviar_correo_marca_enviado(client: TestClient):
    token = _token(client)
    h = {"Authorization": f"Bearer {token}", **DEMO_HEADERS}
    dest = f"test{uuid.uuid4().hex[:6]}@edu.edu"
    created = client.post(
        "/api/communication/correos",
        json={"destinatario": dest, "asunto": "Hola", "cuerpo": "Mensaje"},
        headers=h,
    ).json()["data"]
    assert created["estado"] == "pendiente"

    r = client.post(f"/api/communication/correos/{created['id']}/enviar", headers=h)
    assert r.status_code == 200
    body = r.json()["data"]
    assert body["estado"] == "enviado"


def test_enviar_sms_whatsapp(client: TestClient):
    token = _token(client)
    h = {"Authorization": f"Bearer {token}", **DEMO_HEADERS}

    sms = client.post("/api/communication/sms", json={"telefono": "999999999", "mensaje": "Hola"}, headers=h).json()["data"]
    rs = client.post(f"/api/communication/sms/{sms['id']}/enviar", headers=h)
    assert rs.status_code == 200
    assert rs.json()["data"]["estado"] == "enviado"

    wa = client.post("/api/communication/whatsapp", json={"telefono": "999999999", "mensaje": "Hola"}, headers=h).json()["data"]
    rw = client.post(f"/api/communication/whatsapp/{wa['id']}/enviar", headers=h)
    assert rw.status_code == 200
    assert rw.json()["data"]["estado"] == "enviado"
