from dataclasses import asdict

from fastapi import FastAPI, HTTPException, status
from pydantic import BaseModel, Field

from aplicacion import ServicioOrdenes
from infraestructura import RepositorioSQLite

app = FastAPI(title="API Proyecto Final - Orders", version="1.0.0")

repo_default = RepositorioSQLite("ordenes.db")
servicio = ServicioOrdenes(repo_default)


class OrderIn(BaseModel):
    id: str = Field(min_length=2)
    cliente: str = Field(min_length=2)
    producto: str = Field(min_length=2)
    total: float = Field(gt=0)


class OrderOut(BaseModel):
    id: str
    cliente: str
    producto: str
    total: float
    estado: str


@app.post("/orders", response_model=OrderOut, status_code=status.HTTP_201_CREATED)
def crear_orden(datos: OrderIn) -> dict:
    try:
        orden = servicio.crear_orden(
            orden_id=datos.id,
            cliente=datos.cliente,
            producto=datos.producto,
            total=datos.total,
        )
        return asdict(orden)
    except ValueError as error:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST, detail=str(error)
        ) from error


@app.get("/orders", response_model=list[OrderOut])
def listar_ordenes() -> list[dict]:
    return [asdict(orden) for orden in servicio.listar_ordenes()]


@app.get("/orders/{orden_id}", response_model=OrderOut)
def obtener_orden(orden_id: str) -> dict:
    try:
        orden = servicio.obtener_orden(orden_id)
        return asdict(orden)
    except LookupError as error:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail=str(error)
        ) from error


@app.delete("/orders/{orden_id}", status_code=status.HTTP_204_NO_CONTENT)
def eliminar_orden(orden_id: str) -> None:
    try:
        servicio.eliminar_orden(orden_id)
    except LookupError as error:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail=str(error)
        ) from error
