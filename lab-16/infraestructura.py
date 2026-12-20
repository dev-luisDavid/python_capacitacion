from dominio import OrdenCreada, Order


class RepositorioOrdenesMemoria:
    def __init__(self, almacenamiento: dict[str, Order]) -> None:
        self._almacenamiento = almacenamiento

    def agregar(self, orden: Order) -> None:
        self._almacenamiento[orden.id] = orden

    def obtener(self, orden_id: str) -> Order | None:
        return self._almacenamiento.get(orden_id)


class UnitOfWorkMemoria:
    def __init__(self) -> None:
        self.db_confirmada: dict[str, Order] = {}
        self._transaccion: dict[str, Order] = {}
        self.ordenes = RepositorioOrdenesMemoria(self._transaccion)
        self.eventos: list[OrdenCreada] = []
        self.confirmado = False

    def __enter__(self) -> "UnitOfWorkMemoria":
        self._transaccion = dict(self.db_confirmada)
        self.ordenes = RepositorioOrdenesMemoria(self._transaccion)
        self.eventos = []
        self.confirmado = False
        return self

    def __exit__(self, exc_type, exc_val, exc_tb) -> None:
        if exc_type is not None or not self.confirmado:
            self.rollback()

    def commit(self) -> None:
        self.db_confirmada = dict(self._transaccion)
        self.confirmado = True

    def rollback(self) -> None:
        self._transaccion.clear()
        self.eventos.clear()
        self.confirmado = False
