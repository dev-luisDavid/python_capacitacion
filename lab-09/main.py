from typing import Annotated
from uuid import UUID

from fastapi import Depends, FastAPI, HTTPException, Query, status

from schemas import EstadoTicket, TicketCreate, TicketOut, TicketUpdate

app = FastAPI(title="API de Tickets NOC", version="1.0.0")

_db_tickets: dict[UUID, TicketOut] = {}


def obtener_repositorio() -> dict[UUID, TicketOut]:
    return _db_tickets


RepoDep = Annotated[dict[UUID, TicketOut], Depends(obtener_repositorio)]


@app.post("/tickets", response_model=TicketOut, status_code=status.HTTP_201_CREATED)
def crear_ticket(payload: TicketCreate, repo: RepoDep) -> TicketOut:
    ticket = TicketOut.crear_desde_payload(payload)
    repo[ticket.id] = ticket
    return ticket


@app.get("/tickets", response_model=list[TicketOut])
def listar_tickets(
    repo: RepoDep,
    estado: Annotated[EstadoTicket | None, Query()] = None,
    servicio: Annotated[str | None, Query(min_length=2)] = None,
) -> list[TicketOut]:
    resultados = list(repo.values())
    if estado:
        resultados = [t for t in resultados if t.estado == estado]
    if servicio:
        resultados = [t for t in resultados if t.servicio.lower() == servicio.lower()]
    return resultados


@app.get("/tickets/{ticket_id}", response_model=TicketOut)
def obtener_ticket(ticket_id: UUID, repo: RepoDep) -> TicketOut:
    ticket = repo.get(ticket_id)
    if not ticket:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Ticket no encontrado",
        )
    return ticket


@app.patch("/tickets/{ticket_id}", response_model=TicketOut)
def actualizar_ticket(
    ticket_id: UUID, payload: TicketUpdate, repo: RepoDep
) -> TicketOut:
    ticket = repo.get(ticket_id)
    if not ticket:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Ticket no encontrado",
        )

    cambios = payload.model_dump(exclude_unset=True)
    actualizado = ticket.model_copy(update=cambios)
    repo[ticket_id] = actualizado
    return actualizado


@app.delete("/tickets/{ticket_id}", status_code=status.HTTP_204_NO_CONTENT)
def eliminar_ticket(ticket_id: UUID, repo: RepoDep) -> None:
    if ticket_id not in repo:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Ticket no encontrado",
        )
    del repo[ticket_id]
