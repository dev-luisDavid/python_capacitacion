from dataclasses import dataclass
from typing import Protocol


@dataclass
class Alerta:
    id: str
    equipo: str
    mensaje: str
    resuelta: bool = False


class RepositorioAlertas(Protocol):
    def guardar(self, alerta: Alerta) -> None:
        pass

    def buscar(self, alerta_id: str) -> Alerta | None:
        pass

    def listar_pendientes(self) -> list[Alerta]:
        pass


class ServicioAlertas:
    def __init__(self, repositorio: RepositorioAlertas) -> None:
        self.repositorio = repositorio

    def crear_alerta(self, alerta_id: str, equipo: str, mensaje: str) -> Alerta:
        if self.repositorio.buscar(alerta_id) is not None:
            raise ValueError("Ya existe una alerta con ese ID")

        nueva = Alerta(id=alerta_id, equipo=equipo, mensaje=mensaje)
        self.repositorio.guardar(nueva)
        return nueva

    def resolver_alerta(self, alerta_id: str) -> Alerta:
        alerta = self.repositorio.buscar(alerta_id)
        if alerta is None:
            raise ValueError("No se encontro la alerta")

        alerta.resuelta = True
        self.repositorio.guardar(alerta)
        return alerta

    def ver_pendientes(self) -> list[Alerta]:
        return self.repositorio.listar_pendientes()
