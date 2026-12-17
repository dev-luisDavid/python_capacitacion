from typing import Protocol

from dominio import Order


class RepositorioOrdenes(Protocol):
    def guardar(self, orden: Order) -> None:
        pass

    def obtener(self, orden_id: str) -> Order | None:
        pass

    def listar(self) -> list[Order]:
        pass

    def eliminar(self, orden_id: str) -> bool:
        pass
