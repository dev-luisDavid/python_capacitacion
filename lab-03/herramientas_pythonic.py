import time
from contextlib import contextmanager
from functools import wraps


def reintentar(intentos=3, espera_base=0.5):
    def decorador(func):
        @wraps(func)
        def wrapper(*args, **kwargs):
            for intento in range(1, intentos + 1):
                try:
                    return func(*args, **kwargs)
                except Exception as err:
                    if intento == intentos:
                        raise
                    pausa = espera_base * (2 ** (intento - 1))
                    print(f"Fallo ({err}). Reintentando en {pausa}s...")
                    time.sleep(pausa)

        return wrapper

    return decorador


def dividir_en_lotes(datos, tamano):
    for i in range(0, len(datos), tamano):
        yield datos[i : i + tamano]


@contextmanager
def medir_tiempo(nombre_tarea):
    inicio = time.perf_counter()
    try:
        yield
    finally:
        duracion = time.perf_counter() - inicio
        print(f"[{nombre_tarea}] completado en {duracion:.4f}s")


intentos_realizados = 0


@reintentar(intentos=3, espera_base=0.2)
def consultar_servicio_inestable():
    global intentos_realizados
    intentos_realizados += 1
    if intentos_realizados < 3:
        raise ConnectionError("Timeout del servidor remoto")
    return "Respuesta OK"


if __name__ == "__main__":
    with medir_tiempo("Consulta con reintentos"):
        resultado = consultar_servicio_inestable()
        print(f"Resultado: {resultado}")

    alertas = [f"ALR-{n}" for n in range(1, 9)]
    with medir_tiempo("Procesamiento por lotes"):
        for indice, lote in enumerate(dividir_en_lotes(alertas, 3), start=1):
            print(f"Lote {indice}: {lote}")
