from typing import Literal, Protocol

Severidad = Literal["baja", "media", "alta", "critica"]

SLA_BASE_MINUTOS: dict[Severidad, int] = {
    "critica": 15,
    "alta": 60,
    "media": 240,
    "baja": 480,
}


class CanalAlerta(Protocol):
    def notificar(self, equipo: str, mensaje: str) -> None: ...


def calcular_sla_minutos(severidad: Severidad, cliente_vip: bool = False) -> int:
    if severidad not in SLA_BASE_MINUTOS:
        raise ValueError(f"Severidad no soportada: {severidad}")

    minutos = SLA_BASE_MINUTOS[severidad]
    if cliente_vip:
        minutos = max(5, minutos // 2)
    return minutos


def verificar_escalamiento(
    incidente_id: str,
    severidad: Severidad,
    minutos_transcurridos: int,
    canal: CanalAlerta,
    cliente_vip: bool = False,
) -> bool:
    if minutos_transcurridos < 0:
        raise ValueError("Los minutos transcurridos no pueden ser negativos.")

    limite = calcular_sla_minutos(severidad, cliente_vip=cliente_vip)
    if minutos_transcurridos >= limite:
        canal.notificar(
            "guardia-noc",
            f"SLA excedido en {incidente_id} ({minutos_transcurridos}/{limite} min)",
        )
        return True
    return False
