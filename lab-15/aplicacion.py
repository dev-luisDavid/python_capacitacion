from dominio import Order
from puertos import PuertoNotificacion, PuertoRepositorioOrdenes


class CreateOrder:
    def __init__(
        self,
        repositorio: PuertoRepositorioOrdenes,
        notificador: PuertoNotificacion,
    ) -> None:
        self.repositorio = repositorio
        self.notificador = notificador

    def ejecutar(self, orden_id: str, cliente: str, total: float) -> Order:
        orden = Order(id=orden_id, cliente=cliente, total=total)
        orden.validar()

        if self.repositorio.obtener(orden.id) is not None:
            raise ValueError(f"La orden {orden.id} ya existe")

        self.repositorio.guardar(orden)
        self.notificador.enviar_aviso(
            f"Orden {orden.id} creada para {orden.cliente} por ${orden.total}"
        )
        return orden
