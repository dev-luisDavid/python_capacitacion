from fastapi.testclient import TestClient
from orders_app.main import app, orders

client = TestClient(app)


def setup_function():
    orders.clear()


def test_crear_y_listar_orden():
    resp_crear = client.post("/orders", json={"item": "Mouse", "cantidad": 2})
    assert resp_crear.status_code == 200
    datos = resp_crear.json()
    assert datos["item"] == "Mouse"
    assert datos["cantidad"] == 2

    resp_listar = client.get("/orders")
    assert resp_listar.status_code == 200
    assert len(resp_listar.json()) == 1


def test_borrar_orden():
    client.post("/orders", json={"item": "Teclado", "cantidad": 1})
    resp_borrar = client.delete("/orders/1")
    assert resp_borrar.status_code == 200
    assert client.get("/orders").json() == []
