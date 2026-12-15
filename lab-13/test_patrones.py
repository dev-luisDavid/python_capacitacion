from patrones import (
    AdaptadorProveedor,
    PrecioDescuentoCliente,
    PrecioNormal,
    PrecioUrgente,
    ProveedorExternoAPI,
    cache_simple,
    obtener_total_cotizacion,
)


def test_strategy_precios() -> None:
    assert obtener_total_cotizacion(1000.0, PrecioNormal()) == 1000.0
    assert obtener_total_cotizacion(1000.0, PrecioDescuentoCliente(15)) == 850.0
    assert obtener_total_cotizacion(1000.0, PrecioUrgente()) == 1250.0


def test_decorator_cache() -> None:
    llamadas = 0

    @cache_simple
    def consulta_lenta(servicio: str) -> float:
        nonlocal llamadas
        llamadas += 1
        return 500.0

    assert consulta_lenta("enlace-fibra") == 500.0
    assert consulta_lenta("enlace-fibra") == 500.0
    assert llamadas == 1

    assert consulta_lenta("enlace-mpls") == 500.0
    assert llamadas == 2


def test_adapter_proveedor_externo() -> None:
    api_externa = ProveedorExternoAPI()
    adaptador = AdaptadorProveedor(api_externa)

    precio_final = adaptador.consultar_precio_mxn("SRV-01", tipo_cambio=20.0)
    assert precio_final == 2320.0
