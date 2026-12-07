import json
from pathlib import Path
from typing import Literal, Protocol, TypedDict

Severidad = Literal["alta", "media", "baja"]


class Incidente(TypedDict):
    id: str
    servicio: str
    severidad: Severidad
    minutos_caida: int
    resuelto: bool


class Notificador(Protocol):
    def enviar(self, destino: str, mensaje: str) -> None: ...


class NotificadorConsola:
    def enviar(self, destino: str, mensaje: str) -> None:
        print(f"Para {destino}: {mensaje}")


def cargar_incidentes(ruta: Path) -> list[Incidente]:
    contenido = ruta.read_text(encoding="utf-8")
    datos = json.loads(contenido)
    if not isinstance(datos, list):
        raise ValueError("El archivo JSON debe contener una lista.")
    return datos


def calcular_minutos_por_servicio(incidentes: list[Incidente]) -> dict[str, int]:
    resumen: dict[str, int] = {}
    for item in incidentes:
        if item["resuelto"]:
            srv = item["servicio"]
            resumen[srv] = resumen.get(srv, 0) + item["minutos_caida"]
    return resumen


def generar_alerta_critica(
    incidentes: list[Incidente], notificador: Notificador, destinatario: str
) -> int:
    criticos = [i for i in incidentes if i["severidad"] == "alta" and not i["resuelto"]]
    if criticos:
        ids = ", ".join(c["id"] for c in criticos)
        notificador.enviar(destinatario, f"Incidentes críticos activos: {ids}")
    return len(criticos)


if __name__ == "__main__":
    archivo = Path(__file__).parent.parent / "lab-02" / "incidentes.json"
    registros = cargar_incidentes(archivo)
    totales = calcular_minutos_por_servicio(registros)
    print("Minutos resueltos por servicio:", totales)

    activos = generar_alerta_critica(registros, NotificadorConsola(), "noc@empresa.com")
    print("Críticos sin resolver:", activos)
