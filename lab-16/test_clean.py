import pytest

from aplicacion import CreateOrderInput, CreateOrderUseCase
from infraestructura import UnitOfWorkMemoria


def test_crear_orden_exitosa_y_commit() -> None:
    uow = UnitOfWorkMemoria()
    caso_uso = CreateOrderUseCase(uow)

    entrada = CreateOrderInput(id="ORD-200", cliente="Cliente Norte", total=3200.0)
    salida = caso_uso.ejecutar(entrada)

    assert salida.id == "ORD-200"
    assert salida.estado == "creada"
    assert uow.confirmado is True
    assert "ORD-200" in uow.db_confirmada
    assert len(uow.eventos) == 1
    assert uow.eventos[0].orden_id == "ORD-200"


def test_rollback_si_falla_validacion() -> None:
    uow = UnitOfWorkMemoria()
    caso_uso = CreateOrderUseCase(uow)

    entrada_invalida = CreateOrderInput(
        id="ORD-201", cliente="Cliente Demo", total=-100.0
    )

    with pytest.raises(ValueError, match="mayor a cero"):
        caso_uso.ejecutar(entrada_invalida)

    assert uow.confirmado is False
    assert "ORD-201" not in uow.db_confirmada
    assert len(uow.eventos) == 0


def test_no_permite_orden_duplicada() -> None:
    uow = UnitOfWorkMemoria()
    caso_uso = CreateOrderUseCase(uow)

    entrada = CreateOrderInput(id="ORD-202", cliente="Luis", total=500.0)
    caso_uso.ejecutar(entrada)

    with pytest.raises(ValueError, match="ya existe"):
        caso_uso.ejecutar(entrada)
