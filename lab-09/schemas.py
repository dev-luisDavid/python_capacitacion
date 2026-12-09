from datetime import datetime, timezone
from typing import Literal
from uuid import UUID, uuid4

from pydantic import BaseModel, Field

Prioridad = Literal["baja", "media", "alta", "critica"]
EstadoTicket = Literal["abierto", "en_progreso", "resuelto"]


class TicketCreate(BaseModel):
    titulo: str = Field(min_length=5, max_length=120)
    servicio: str = Field(min_length=2, max_length=60)
    prioridad: Prioridad = "media"


class TicketUpdate(BaseModel):
    titulo: str | None = Field(default=None, min_length=5, max_length=120)
    prioridad: Prioridad | None = None
    estado: EstadoTicket | None = None


class TicketOut(BaseModel):
    id: UUID
    titulo: str
    servicio: str
    prioridad: Prioridad
    estado: EstadoTicket
    creado_en: datetime

    @classmethod
    def crear_desde_payload(cls, data: TicketCreate) -> "TicketOut":
        return cls(
            id=uuid4(),
            titulo=data.titulo,
            servicio=data.servicio,
            prioridad=data.prioridad,
            estado="abierto",
            creado_en=datetime.now(timezone.utc),
        )
