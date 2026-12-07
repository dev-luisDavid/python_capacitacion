import csv
import json
import logging
from datetime import datetime, timezone
from pathlib import Path

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s",
    datefmt="%Y-%m-%d %H:%M:%S",
)
logger = logging.getLogger(__name__)


def procesar_csv_a_json(ruta_csv: Path, ruta_salida: Path) -> None:
    if not ruta_csv.exists():
        logger.error("No se encontró el archivo de entrada: %s", ruta_csv)
        return

    logger.info("Iniciando lectura de %s", ruta_csv.name)
    latencias: list[float] = []
    por_estado: dict[str, int] = {}
    omitidos = 0

    with ruta_csv.open(encoding="utf-8", newline="") as f:
        lector = csv.DictReader(f)
        for fila in lector:
            estado = fila.get("estado", "desconocido")
            por_estado[estado] = por_estado.get(estado, 0) + 1

            try:
                latencia = float(fila["latencia_ms"])
                latencias.append(latencia)
            except (ValueError, KeyError):
                omitidos += 1
                logger.warning(
                    "Latencia inválida en enlace %s; se omite del promedio",
                    fila.get("enlace_id", "N/A"),
                )

    promedio_latencia = round(sum(latencias) / len(latencias), 2) if latencias else 0.0

    reporte = {
        "generado_en": datetime.now(timezone.utc).isoformat(),
        "total_registros": sum(por_estado.values()),
        "registros_omitidos_latencia": omitidos,
        "latencia_promedio_ms": promedio_latencia,
        "conteo_por_estado": por_estado,
    }

    ruta_salida.write_text(
        json.dumps(reporte, indent=2, ensure_ascii=False) + "\n",
        encoding="utf-8",
    )
    logger.info("Reporte exportado correctamente en %s", ruta_salida.name)


if __name__ == "__main__":
    base = Path(__file__).parent
    procesar_csv_a_json(base / "enlaces.csv", base / "metricas_enlaces.json")
