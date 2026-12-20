from dataclasses import dataclass
from typing import Protocol

from dominio import OrdenCreada, Order


@dataclass(frozen=True)
class CreateOrderInput:
    id: str
    cliente: str
    total: float


@dataclass(frozen=True)
class CreateOrderOutput:
    id: str
    cliente: str
    total: float
    estado: str


class RepositorioOrdenes(Protocol):
    def agregar(self, orden: Order) -> None:
        pass

    def obtener(self, orden_id: str) -> Order | None:
        pass


class UnitOfWork(Protocol):
    ordenes: RepositorioOrdenes
    eventos: list[OrdenCreada]

    def __enter__(self) -> "UnitOfWork":
        pass

    def __exit__(self, exc_type, exc_val, exc_tb) -> None:
        pass

    def commit(self) -> None:
        pass

    def rollback(self) -> None:
        pass


class CreateOrderUseCase:
    def __init__(self, uow: UnitOfWork) -> None:
        self.uow = uow

    def ejecutar(self, datos: CreateOrderInput) -> CreateOrderOutput:
        with self.uow:
            if self.uow.ordenes.obtener(datos.id) is not None:
                raise ValueError(f"La orden {datos.id} ya existe")

            orden = Order(id=datos.id, cliente=datos.cliente, total=datos.total)
            orden.validar()

            self.uow.ordenes.agregar(orden)
            self.uow.eventos.append(
                OrdenCreada(orden_id=orden.id, cliente=orden.cliente, total=orden.total)
            )
            self.uow.commit()

            return CreateOrderOutput(
                id=orden.id,
                cliente=orden.cliente,
                total=orden.total,
                estado=orden.estado,
            )
