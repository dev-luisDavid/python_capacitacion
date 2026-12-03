import json


def cargar_y_filtrar(ruta):
    try:
        with open(ruta, encoding="utf-8") as f:
            registros = json.load(f)

        if not isinstance(registros, list):
            raise ValueError("El archivo no contiene una lista válida.")

        resueltos = [r for r in registros if r.get("resuelto")]
        total_minutos = sum(r.get("minutos_caida", 0) for r in resueltos)

        tiempos_por_servicio = {}
        for item in resueltos:
            srv = item["servicio"]
            tiempos_por_servicio[srv] = (
                tiempos_por_servicio.get(srv, 0) + item["minutos_caida"]
            )

        print(f"Incidentes resueltos: {len(resueltos)}")
        print(f"Tiempo total acumulado: {total_minutos} min")
        print(f"Desglose por servicio: {tiempos_por_servicio}")

    except FileNotFoundError:
        print(f"No existe el archivo: {ruta}")
    except json.JSONDecodeError:
        print(f"El archivo {ruta} tiene un error de sintaxis JSON.")
    except (KeyError, ValueError) as err:
        print(f"Error en la estructura de datos: {err}")


if __name__ == "__main__":
    cargar_y_filtrar("incidentes.json")
    cargar_y_filtrar("archivo_faltante.json")
