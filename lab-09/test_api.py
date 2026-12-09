import pytest
from fastapi.testclient import TestClient

from main import _db_tickets, app

client = TestClient(app)


@pytest.fixture(autouse=True)
def limpiar_repo():
    _db_tickets.clear()
    yield
    _db_tickets.clear()


def test_crud_completo_tickets() -> None:
    resp_crear = client.post(
        "/tickets",
        json={
            "titulo": "Caida de enlace MPLS Sucursal Norte",
            "servicio": "Red-WAN",
            "prioridad": "alta",
        },
    )
    assert resp_crear.status_code == 201
    creado = resp_crear.json()
    ticket_id = creado["id"]
    assert creado["estado"] == "abierto"

    resp_lista = client.get("/tickets", params={"servicio": "red-wan"})
    assert resp_lista.status_code == 200
    assert len(resp_lista.json()) == 1

    resp_patch = client.patch(f"/tickets/{ticket_id}", json={"estado": "en_progreso"})
    assert resp_patch.status_code == 200
    assert resp_patch.json()["estado"] == "en_progreso"

    resp_del = client.delete(f"/tickets/{ticket_id}")
    assert resp_del.status_code == 204

    resp_404 = client.get(f"/tickets/{ticket_id}")
    assert resp_404.status_code == 404


def test_validacion_payload_invalido() -> None:
    resp = client.post(
        "/tickets",
        json={"titulo": "abc", "servicio": "X", "prioridad": "urgente"},
    )
    assert resp.status_code == 422
