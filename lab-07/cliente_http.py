import time
from pathlib import Path

import httpx


def obtener_con_reintentos(
    client: httpx.Client, url: str, max_intentos: int = 3, espera_base: float = 0.3
) -> dict:
    for intento in range(1, max_intentos + 1):
        try:
            respuesta = client.get(url)
            respuesta.raise_for_status()
            return respuesta.json()
        except (
            httpx.TimeoutException,
            httpx.HTTPStatusError,
            httpx.RequestError,
        ) as err:
            if (
                isinstance(err, httpx.HTTPStatusError)
                and err.response.status_code < 500
            ):
                raise
            if intento == max_intentos:
                raise
            time.sleep(espera_base * (2 ** (intento - 1)))
    raise RuntimeError("No se pudo completar la petición HTTP.")


def descargar_por_streaming(client: httpx.Client, url: str, destino: Path) -> int:
    bytes_escritos = 0
    with client.stream("GET", url) as respuesta:
        respuesta.raise_for_status()
        with destino.open("wb") as archivo:
            for chunk in respuesta.iter_bytes(chunk_size=1024):
                archivo.write(chunk)
                bytes_escritos += len(chunk)
    return bytes_escritos


def crear_transporte_simulado() -> httpx.MockTransport:
    estado = {"intentos": 0}

    def handler(request: httpx.Request) -> httpx.Response:
        if request.url.path == "/v1/status":
            estado["intentos"] += 1
            if estado["intentos"] < 3:
                return httpx.Response(
                    503, json={"error": "Servicio temporalmente no disponible"}
                )
            return httpx.Response(
                200, json={"servicio": "core-noc", "estado": "operativo"}
            )

        if request.url.path == "/v1/export/reporte.csv":
            contenido = b"id,nodo,latencia_ms\n1,MX-01,14.2\n2,MX-02,19.8\n" * 200
            return httpx.Response(200, content=contenido)

        return httpx.Response(404, json={"error": "Ruta no encontrada"})

    return httpx.MockTransport(handler)


if __name__ == "__main__":
    timeout = httpx.Timeout(connect=3.0, read=5.0, write=5.0, pool=3.0)
    transporte = crear_transporte_simulado()

    with httpx.Client(
        base_url="https://api.interno.local", timeout=timeout, transport=transporte
    ) as client:
        datos = obtener_con_reintentos(client, "/v1/status")
        print("Respuesta recibida:", datos)

        archivo_destino = Path(__file__).parent / "reporte_descargado.csv"
        total_bytes = descargar_por_streaming(
            client, "/v1/export/reporte.csv", archivo_destino
        )
        print(
            f"Descarga streaming completada: {total_bytes} bytes"
            f"en {archivo_destino.name}"
        )
