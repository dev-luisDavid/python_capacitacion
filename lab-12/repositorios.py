import sqlite3

from servicio import Alerta


class RepositorioMemoria:
    def __init__(self) -> None:
        self.alertas: dict[str, Alerta] = {}

    def guardar(self, alerta: Alerta) -> None:
        self.alertas[alerta.id] = alerta

    def buscar(self, alerta_id: str) -> Alerta | None:
        return self.alertas.get(alerta_id)

    def listar_pendientes(self) -> list[Alerta]:
        pendientes = []
        for alerta in self.alertas.values():
            if not alerta.resuelta:
                pendientes.append(alerta)
        return pendientes


class RepositorioSQL:
    def __init__(self, ruta_db: str = ":memory:") -> None:
        self.conexion = sqlite3.connect(ruta_db)
        self.conexion.execute("""
            CREATE TABLE IF NOT EXISTS alertas (
                id TEXT PRIMARY KEY,
                equipo TEXT,
                mensaje TEXT,
                resuelta INTEGER
            )
            """)
        self.conexion.commit()

    def guardar(self, alerta: Alerta) -> None:
        self.conexion.execute(
            """
            INSERT OR REPLACE INTO alertas (id, equipo, mensaje, resuelta)
            VALUES (?, ?, ?, ?)
            """,
            (alerta.id, alerta.equipo, alerta.mensaje, int(alerta.resuelta)),
        )
        self.conexion.commit()

    def buscar(self, alerta_id: str) -> Alerta | None:
        cursor = self.conexion.execute(
            "SELECT id, equipo, mensaje, resuelta FROM alertas WHERE id = ?",
            (alerta_id,),
        )
        fila = cursor.fetchone()
        if fila is None:
            return None
        return Alerta(
            id=fila[0],
            equipo=fila[1],
            mensaje=fila[2],
            resuelta=bool(fila[3]),
        )

    def listar_pendientes(self) -> list[Alerta]:
        cursor = self.conexion.execute(
            "SELECT id, equipo, mensaje, resuelta FROM alertas WHERE resuelta = 0"
        )
        pendientes = []
        for fila in cursor.fetchall():
            pendientes.append(
                Alerta(
                    id=fila[0],
                    equipo=fila[1],
                    mensaje=fila[2],
                    resuelta=bool(fila[3]),
                )
            )
        return pendientes
