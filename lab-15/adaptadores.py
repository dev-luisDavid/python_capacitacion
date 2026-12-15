import sqlite3

from dominio import Order


class AdaptadorMemoria:
    def __init__(self) -> None:
        self.ordenes: dict[str, Order] = {}

    def guardar(self, orden: Order) -> None:
        self.ordenes[orden.id] = orden

    def obtener(self, orden_id: str) -> Order | None:
        return self.ordenes.get(orden_id)


class AdaptadorSQLite:
    def __init__(self, ruta_db: str = ":memory:") -> None:
        self.conexion = sqlite3.connect(ruta_db)
        self.conexion.execute("""
            CREATE TABLE IF NOT EXISTS ordenes (
                id TEXT PRIMARY KEY,
                cliente TEXT,
                total REAL
            )
            """)
        self.conexion.commit()

    def guardar(self, orden: Order) -> None:
        self.conexion.execute(
            "INSERT OR REPLACE INTO ordenes (id, cliente, total) VALUES (?, ?, ?)",
            (orden.id, orden.cliente, orden.total),
        )
        self.conexion.commit()

    def obtener(self, orden_id: str) -> Order | None:
        cursor = self.conexion.execute(
            "SELECT id, cliente, total FROM ordenes WHERE id = ?",
            (orden_id,),
        )
        fila = cursor.fetchone()
        if fila is None:
            return None
        return Order(id=fila[0], cliente=fila[1], total=fila[2])


class AdaptadorNotificacionHTTPSimulado:
    def __init__(self) -> None:
        self.mensajes_enviados: list[str] = []

    def enviar_aviso(self, mensaje: str) -> bool:
        self.mensajes_enviados.append(mensaje)
        return True
