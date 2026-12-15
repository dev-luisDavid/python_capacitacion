from typing import Protocol

from dominio import Order


class PuertoRepositorioOrdenes(Protocol):
    def guardar(self, orden: Order) -> None:
        pass

    def obtener(self, orden_id: str) -> Order | None:
        pass


class PuertoNotificacion(Protocol):
    def enviar_aviso(self, mensaje: str) -> bool:
        pass
