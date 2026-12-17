"""The patient web page's endpoints (#59): join the queue, follow the ticket, cancel it (v0.2.7). No login."""

from typing import Annotated, Literal

from fastapi import APIRouter, Request
from pydantic import BaseModel, ConfigDict, StringConstraints
from sqlalchemy.exc import OperationalError

from app import limits, queue
from app.db import engine
from app.queue import ApiError
from app.staff_api import ClinicId, IdempotencyKey, TicketId, write

router = APIRouter()


class WebTicketInput(BaseModel):
    model_config = ConfigDict(extra="forbid")
    phone: Annotated[str, StringConstraints(pattern=r"^\+233[0-9]{9}$")]  # Ghana mobiles only: every one gets texted
    travelBand: Literal["under_15", "15_30", "30_60", "over_60"]
    language: Literal["en", "tw"]


def limited(window: limits.Window, key: str) -> None:
    wait = window.wait(key)
    if wait:
        raise ApiError(429, "Too many requests", "Please try again later.", headers={"Retry-After": str(wait)})


def address(request: Request) -> str:
    return request.client.host if request.client else "unknown"


@router.post("/clinics/{clinicId}/web-tickets", operation_id="joinFromWeb")
def join_from_web(clinicId: ClinicId, body: WebTicketInput, request: Request,
                  key: IdempotencyKey = None):
    # Limits first, before the key is claimed, so a 429 is never stored and replayed.
    limited(limits.JOINS_PER_ADDRESS, address(request))
    limited(limits.JOINS_PER_PHONE, limits.phone_key(body.phone))
    try:
        return write(request, "web", clinicId, key, body, lambda conn: (201, queue.create_web_ticket(
            conn, clinicId, body.phone, body.travelBand, body.language)))
    except OperationalError:
        # The database failed, not the patient (main.py answers 503 or 500), so this try doesn't count.
        limits.JOINS_PER_ADDRESS.give_back(address(request))
        limits.JOINS_PER_PHONE.give_back(limits.phone_key(body.phone))
        raise


@router.get("/web-tickets/{ticketId}", operation_id="getWebTicket")
def get_web_ticket(ticketId: TicketId, request: Request):
    # ponytail: a read lost to an outage isn't given back. At 120 a minute that can't lock a page out.
    limited(limits.READS_PER_ADDRESS, address(request))
    with engine.begin() as conn:
        return queue.web_ticket(conn, ticketId)


@router.post("/web-tickets/{ticketId}/cancel", operation_id="cancelWebTicket")
def cancel_web_ticket(ticketId: TicketId, request: Request, key: IdempotencyKey = None):
    # The ticket id is the only key to the page, as for the read, so it can only ever cancel itself.
    limited(limits.READS_PER_ADDRESS, address(request))
    with engine.begin() as conn:
        clinic = queue.web_clinic(conn, ticketId)
    return write(request, "web", clinic, key, None,
                 lambda conn: (200, queue.public_json(queue.patient_cancel(conn, clinic, ticketId))))
