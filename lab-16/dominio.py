from dataclasses import dataclass


@dataclass
class Order:
    id: str
    cliente: str
    total: float
    estado: str = "creada"

    def validar(self) -> None:
        if not self.cliente.strip():
            raise ValueError("El nombre del cliente es obligatorio")
        if self.total <= 0:
            raise ValueError("El total debe ser mayor a cero")


@dataclass(frozen=True)
class OrdenCreada:
    orden_id: str
    cliente: str
    total: float
