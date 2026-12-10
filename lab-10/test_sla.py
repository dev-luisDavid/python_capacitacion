from unittest.mock import Mock

import pytest
from hypothesis import given
from hypothesis import strategies as st

from sla import calcular_sla_minutos, verificar_escalamiento


@pytest.mark.parametrize(
    ("severidad", "cliente_vip", "esperado"),
    [
        ("critica", False, 15),
        ("critica", True, 7),
        ("alta", False, 60),
        ("alta", True, 30),
        ("media", False, 240),
        ("baja", True, 240),
    ],
)
def test_calcular_sla_por_severidad_y_vip(
    severidad: str, cliente_vip: bool, esperado: int
) -> None:
    assert calcular_sla_minutos(severidad, cliente_vip=cliente_vip) == esperado  # type: ignore[arg-type]


def test_severidad_invalida_lanza_error() -> None:
    with pytest.raises(ValueError, match="Severidad no soportada"):
        calcular_sla_minutos("urgente")  # type: ignore[arg-type]


def test_escalamiento_notifica_cuando_excede_sla() -> None:
    canal_mock = Mock()

    escalado = verificar_escalamiento(
        incidente_id="INC-402",
        severidad="alta",
        minutos_transcurridos=65,
        canal=canal_mock,
    )

    assert escalado is True
    canal_mock.notificar.assert_called_once_with(
        "guardia-noc",
        "SLA excedido en INC-402 (65/60 min)",
    )


def test_sin_escalamiento_dentro_de_tiempo() -> None:
    canal_mock = Mock()

    escalado = verificar_escalamiento(
        incidente_id="INC-403",
        severidad="alta",
        minutos_transcurridos=20,
        canal=canal_mock,
    )

    assert escalado is False
    canal_mock.notificar.assert_not_called()


def test_minutos_negativos_lanza_error() -> None:
    with pytest.raises(ValueError, match="negativos"):
        verificar_escalamiento("INC-404", "baja", -5, Mock())


@given(
    severidad=st.sampled_from(["baja", "media", "alta", "critica"]),
    cliente_vip=st.booleans(),
)
def test_propiedad_sla_siempre_positivo_y_vip_menor_o_igual(
    severidad: str, cliente_vip: bool
) -> None:
    sla_normal = calcular_sla_minutos(severidad, cliente_vip=False)  # type: ignore[arg-type]
    sla_evaluado = calcular_sla_minutos(severidad, cliente_vip=cliente_vip)  # type: ignore[arg-type]

    assert sla_evaluado >= 5
    assert sla_evaluado <= sla_normal
