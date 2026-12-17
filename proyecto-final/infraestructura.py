import sqlite3

from dominio import Order


class RepositorioMemoria:
    def __init__(self) -> None:
        self.ordenes: dict[str, Order] = {}

    def guardar(self, orden: Order) -> None:
        self.ordenes[orden.id] = orden

    def obtener(self, orden_id: str) -> Order | None:
        return self.ordenes.get(orden_id)

    def listar(self) -> list[Order]:
        return list(self.ordenes.values())

    def eliminar(self, orden_id: str) -> bool:
        if orden_id in self.ordenes:
            del self.ordenes[orden_id]
            return True
        return False


class RepositorioSQLite:
    def __init__(self, ruta_db: str = "ordenes.db") -> None:
        self.conexion = sqlite3.connect(ruta_db, check_same_thread=False)
        self.conexion.execute("""
            CREATE TABLE IF NOT EXISTS ordenes (
                id TEXT PRIMARY KEY,
                cliente TEXT,
                producto TEXT,
                total REAL,
                estado TEXT
            )
            """)
        self.conexion.commit()

    def guardar(self, orden: Order) -> None:
        self.conexion.execute(
            """
            INSERT OR REPLACE INTO ordenes (id, cliente, producto, total, estado)
            VALUES (?, ?, ?, ?, ?)
            """,
            (orden.id, orden.cliente, orden.producto, orden.total, orden.estado),
        )
        self.conexion.commit()

    def obtener(self, orden_id: str) -> Order | None:
        cursor = self.conexion.execute(
            "SELECT id, cliente, producto, total, estado FROM ordenes WHERE id = ?",
            (orden_id,),
        )
        fila = cursor.fetchone()
        if fila is None:
            return None
        return Order(
            id=fila[0],
            cliente=fila[1],
            producto=fila[2],
            total=fila[3],
            estado=fila[4],
        )

    def listar(self) -> list[Order]:
        cursor = self.conexion.execute(
            "SELECT id, cliente, producto, total, estado FROM ordenes"
        )
        ordenes = []
        for fila in cursor.fetchall():
            ordenes.append(
                Order(
                    id=fila[0],
                    cliente=fila[1],
                    producto=fila[2],
                    total=fila[3],
                    estado=fila[4],
                )
            )
        return ordenes

    def eliminar(self, orden_id: str) -> bool:
        cursor = self.conexion.execute("DELETE FROM ordenes WHERE id = ?", (orden_id,))
        self.conexion.commit()
        return cursor.rowcount > 0
