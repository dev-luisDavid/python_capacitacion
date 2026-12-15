from typing import Callable, Protocol


class EstrategiaPrecio(Protocol):
    def calcular(self, precio_base: float) -> float:
        pass


class PrecioNormal:
    def calcular(self, precio_base: float) -> float:
        return precio_base


class PrecioDescuentoCliente:
    def __init__(self, porcentaje: float) -> None:
        self.porcentaje = porcentaje

    def calcular(self, precio_base: float) -> float:
        descuento = precio_base * (self.porcentaje / 100)
        return round(precio_base - descuento, 2)


class PrecioUrgente:
    def calcular(self, precio_base: float) -> float:
        return round(precio_base * 1.25, 2)


def obtener_total_cotizacion(precio_base: float, estrategia: EstrategiaPrecio) -> float:
    return estrategia.calcular(precio_base)


def cache_simple(funcion: Callable[[str], float]) -> Callable[[str], float]:
    memoria: dict[str, float] = {}

    def envoltura(clave: str) -> float:
        if clave not in memoria:
            memoria[clave] = funcion(clave)
        return memoria[clave]

    return envoltura


class ProveedorExternoAPI:
    def obtener_tarifa_bruta(self, codigo_item: str) -> dict:
        return {
            "item_code": codigo_item,
            "cost_usd": 100.0,
            "tax_rate": 0.16,
        }


class AdaptadorProveedor:
    def __init__(self, proveedor: ProveedorExternoAPI) -> None:
        self.proveedor = proveedor

    def consultar_precio_mxn(self, codigo: str, tipo_cambio: float = 20.0) -> float:
        datos = self.proveedor.obtener_tarifa_bruta(codigo)
        subtotal = datos["cost_usd"] * (1 + datos["tax_rate"])
        return round(subtotal * tipo_cambio, 2)
