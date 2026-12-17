from dataclasses import dataclass


@dataclass
class Order:
    id: str
    cliente: str
    producto: str
    total: float
    estado: str = "creada"

    def validar(self) -> None:
        if not self.cliente.strip():
            raise ValueError("El cliente es obligatorio")
        if not self.producto.strip():
            raise ValueError("El producto es obligatorio")
        if self.total <= 0:
            raise ValueError("El total debe ser mayor a cero")
