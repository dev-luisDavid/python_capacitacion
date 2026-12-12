import pytest

from repositorios import RepositorioMemoria, RepositorioSQL
from servicio import RepositorioAlertas, ServicioAlertas


def probar_flujo_completo(repo: RepositorioAlertas) -> None:
    servicio = ServicioAlertas(repo)

    servicio.crear_alerta("A-01", "Router-01", "Sin respuesta ping")
    servicio.crear_alerta("A-02", "Switch-02", "Puerto caido")

    assert len(servicio.ver_pendientes()) == 2

    servicio.resolver_alerta("A-01")

    pendientes = servicio.ver_pendientes()
    assert len(pendientes) == 1
    assert pendientes[0].id == "A-02"


def test_lsp_repositorio_memoria() -> None:
    repo = RepositorioMemoria()
    probar_flujo_completo(repo)


def test_lsp_repositorio_sql() -> None:
    repo = RepositorioSQL(":memory:")
    probar_flujo_completo(repo)


def test_errores_validacion() -> None:
    servicio = ServicioAlertas(RepositorioMemoria())
    servicio.crear_alerta("A-01", "Router-01", "Sin respuesta ping")

    with pytest.raises(ValueError):
        servicio.crear_alerta("A-01", "Router-01", "Duplicada")

    with pytest.raises(ValueError):
        servicio.resolver_alerta("A-99")
