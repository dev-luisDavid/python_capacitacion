import pytest
from fastapi.testclient import TestClient

import api
from aplicacion import ServicioOrdenes
from infraestructura import RepositorioMemoria, RepositorioSQLite

client = TestClient(api.app)


@pytest.fixture(autouse=True)
def usar_db_memoria():
    repo_temp = RepositorioMemoria()
    api.servicio = ServicioOrdenes(repo_temp)
    yield


def test_servicio_con_sqlite_memoria() -> None:
    repo = RepositorioSQLite(":memory:")
    servicio = ServicioOrdenes(repo)

    creada = servicio.crear_orden("ORD-1", "Luis", "Teclado", 1200.0)
    assert creada.id == "ORD-1"
    assert len(servicio.listar_ordenes()) == 1

    servicio.eliminar_orden("ORD-1")
    assert len(servicio.listar_ordenes()) == 0


def test_api_crud_completo() -> None:
    resp = client.post(
        "/orders",
        json={
            "id": "ORD-10",
            "cliente": "Empresa Demo",
            "producto": "Monitor 32",
            "total": 8500.0,
        },
    )
    assert resp.status_code == 201
    assert resp.json()["estado"] == "creada"

    resp_lista = client.get("/orders")
    assert resp_lista.status_code == 200
    assert len(resp_lista.json()) == 1

    resp_get = client.get("/orders/ORD-10")
    assert resp_get.status_code == 200
    assert resp_get.json()["cliente"] == "Empresa Demo"

    resp_del = client.delete("/orders/ORD-10")
    assert resp_del.status_code == 204

    resp_404 = client.get("/orders/ORD-10")
    assert resp_404.status_code == 404
