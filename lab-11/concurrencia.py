import asyncio
import math
import time
from concurrent.futures import ProcessPoolExecutor

import httpx


def _handler_sincrono(request: httpx.Request) -> httpx.Response:
    time.sleep(0.15)
    return httpx.Response(200, json={"url": str(request.url), "ok": True})


async def _handler_asincrono(request: httpx.Request) -> httpx.Response:
    await asyncio.sleep(0.15)
    return httpx.Response(200, json={"url": str(request.url), "ok": True})


def fetch_sincrono(urls: list[str]) -> list[dict]:
    transport = httpx.MockTransport(_handler_sincrono)
    resultados: list[dict] = []
    with httpx.Client(transport=transport, base_url="https://api.noc.local") as client:
        for url in urls:
            resp = client.get(url)
            resultados.append(resp.json())
    return resultados


async def _descargar_una(
    client: httpx.AsyncClient, semaforo: asyncio.Semaphore, url: str
) -> dict:
    async with semaforo:
        resp = await client.get(url)
        return resp.json()


async def fetch_concurrente(urls: list[str], max_concurrencia: int = 5) -> list[dict]:
    transport = httpx.MockTransport(_handler_asincrono)
    semaforo = asyncio.Semaphore(max_concurrencia)
    async with httpx.AsyncClient(
        transport=transport, base_url="https://api.noc.local"
    ) as client:
        tareas = [_descargar_una(client, semaforo, url) for url in urls]
        return await asyncio.gather(*tareas)


def calculo_pesado_cpu(n: int) -> int:
    total = 0
    for i in range(1, n + 1):
        total += math.isqrt(i * i + 12345)
    return total


def comparar_cpu_bound(cargas: list[int]) -> tuple[float, float]:
    inicio_sec = time.perf_counter()
    res_sec = [calculo_pesado_cpu(c) for c in cargas]
    tiempo_sec = time.perf_counter() - inicio_sec

    inicio_par = time.perf_counter()
    with ProcessPoolExecutor() as executor:
        res_par = list(executor.map(calculo_pesado_cpu, cargas))
    tiempo_par = time.perf_counter() - inicio_par

    assert res_sec == res_par
    return tiempo_sec, tiempo_par


async def main() -> None:
    urls = [f"/nodos/MX-{i:02d}/salud" for i in range(1, 21)]

    t0 = time.perf_counter()
    res_sync = fetch_sincrono(urls)
    t_sync = time.perf_counter() - t0

    t1 = time.perf_counter()
    res_async = await fetch_concurrente(urls, max_concurrencia=5)
    t_async = time.perf_counter() - t1

    assert len(res_sync) == len(res_async) == 20
    print(f"I/O Síncrono (20 peticiones):    {t_sync:.3f} s")
    print(f"I/O Asíncrono (semáforo=5):      {t_async:.3f} s")
    print(f"Aceleración I/O:                 {t_sync / t_async:.1f}x más rápido\n")

    cargas = [1_500_000] * 6
    t_cpu_sec, t_cpu_par = comparar_cpu_bound(cargas)
    print(f"CPU Secuencial (6 bloques):      {t_cpu_sec:.3f} s")
    print(f"CPU ProcessPoolExecutor:         {t_cpu_par:.3f} s")
    print(f"Aceleración CPU:                 {t_cpu_sec / t_cpu_par:.1f}x más rápido")


if __name__ == "__main__":
    asyncio.run(main())
