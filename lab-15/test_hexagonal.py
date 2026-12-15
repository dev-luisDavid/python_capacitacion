import pytest

from adaptadores import (
    AdaptadorMemoria,
    AdaptadorNotificacionHTTPSimulado,
    AdaptadorSQLite,
)
from aplicacion import CreateOrder
from puertos import PuertoRepositorioOrdenes


def validar_contrato_repositorio(repo: PuertoRepositorioOrdenes) -> None:
    notificador = AdaptadorNotificacionHTTPSimulado()
    caso_uso = CreateOrder(repositorio=repo, notificador=notificador)

    creada = caso_uso.ejecutar("ORD-100", "Empresa Norte", 4500.0)
    assert creada.id == "ORD-100"

    guardada = repo.obtener("ORD-100")
    assert guardada is not None
    assert guardada.cliente == "Empresa Norte"
    assert guardada.total == 4500.0

    assert len(notificador.mensajes_enviados) == 1
    assert "ORD-100" in notificador.mensajes_enviados[0]


def test_caso_uso_con_adaptador_memoria() -> None:
    repo = AdaptadorMemoria()
    validar_contrato_repositorio(repo)


def test_caso_uso_con_adaptador_sqlite() -> None:
    repo = AdaptadorSQLite(":memory:")
    validar_contrato_repositorio(repo)


def test_reglas_dominio_en_caso_uso() -> None:
    repo = AdaptadorMemoria()
    notificador = AdaptadorNotificacionHTTPSimulado()
    caso_uso = CreateOrder(repositorio=repo, notificador=notificador)

    with pytest.raises(ValueError, match="mayor a cero"):
        caso_uso.ejecutar("ORD-101", "Cliente Demo", -50.0)

    assert len(notificador.mensajes_enviados) == 0
