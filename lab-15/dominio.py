from dataclasses import dataclass


@dataclass
class Order:
    id: str
    cliente: str
    total: float

    def validar(self) -> None:
        if not self.cliente.strip():
            raise ValueError("El nombre del cliente no puede estar vacio")
        if self.total <= 0:
            raise ValueError("El total de la orden debe ser mayor a cero")
