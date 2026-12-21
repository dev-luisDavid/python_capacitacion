from fastapi import FastAPI, HTTPException
from pydantic import BaseModel

app = FastAPI(title="Orders API")

orders = []


class OrderCreate(BaseModel):
    item: str
    cantidad: int = 1


@app.get("/orders")
def listar_ordenes():
    return orders


@app.post("/orders")
def crear_orden(order: OrderCreate):
    nueva = {
        "id": len(orders) + 1,
        "item": order.item,
        "cantidad": order.cantidad,
    }
    orders.append(nueva)
    return nueva


@app.delete("/orders/{order_id}")
def borrar_orden(order_id: int):
    for i, o in enumerate(orders):
        if o["id"] == order_id:
            orders.pop(i)
            return {"mensaje": f"Orden {order_id} eliminada"}
    raise HTTPException(status_code=404, detail="Orden no encontrada")
