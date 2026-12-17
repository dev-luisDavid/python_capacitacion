from dominio import Order
from puertos import RepositorioOrdenes


class ServicioOrdenes:
    def __init__(self, repositorio: RepositorioOrdenes) -> None:
        self.repositorio = repositorio

    def crear_orden(
        self, orden_id: str, cliente: str, producto: str, total: float
    ) -> Order:
        orden = Order(id=orden_id, cliente=cliente, producto=producto, total=total)
        orden.validar()

        if self.repositorio.obtener(orden.id) is not None:
            raise ValueError(f"La orden {orden.id} ya existe")

        self.repositorio.guardar(orden)
        return orden

    def listar_ordenes(self) -> list[Order]:
        return self.repositorio.listar()

    def obtener_orden(self, orden_id: str) -> Order:
        orden = self.repositorio.obtener(orden_id)
        if orden is None:
            raise LookupError(f"Orden {orden_id} no encontrada")
        return orden

    def eliminar_orden(self, orden_id: str) -> None:
        borrada = self.repositorio.eliminar(orden_id)
        if not borrada:
            raise LookupError(f"Orden {orden_id} no encontrada")
