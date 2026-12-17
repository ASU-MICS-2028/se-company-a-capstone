"""The patient web page's endpoints (#59): join the queue, follow the ticket, cancel it (v0.2.7). No login."""

from typing import Annotated, Literal

from fastapi import APIRouter, Request
from pydantic import BaseModel, ConfigDict, StringConstraints
from sqlalchemy import text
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


def answered(key: str | None) -> bool:
    """True if this Idempotency-Key already has a stored answer (run_once's 24 hours), so the request is a replay."""
    if key is None:
        return False
    with engine.connect() as conn:
        return conn.execute(text("""
            select 1 from idempotency_keys where scope = 'web' and key = :key and status_code is not null
              and created_at >= now() - interval '24 hours'
        """), {"key": key}).first() is not None


@router.post("/clinics/{clinicId}/web-tickets", operation_id="joinFromWeb")
def join_from_web(clinicId: ClinicId, body: WebTicketInput, request: Request,
                  key: IdempotencyKey = None):
    # Limits first, before the key is claimed, so a 429 is never stored and replayed. A retry of a join that was
    # already answered (the reply was lost) only reads the stored answer, so it doesn't count against the limits.
    counted = [(limits.JOINS_PER_ADDRESS_BURST, address(request)), (limits.JOINS_PER_ADDRESS, address(request)),
               (limits.JOINS_PER_PHONE, limits.phone_key(body.phone))]
    if answered(key):
        counted = []
    for window, who in counted:
        limited(window, who)
    try:
        return write(request, "web", clinicId, key, body, lambda conn: (201, queue.create_web_ticket(
            conn, clinicId, body.phone, body.travelBand, body.language)))
    except OperationalError:
        # The database failed, not the patient (main.py answers 503 or 500), so this try doesn't count.
        for window, who in counted:
            window.give_back(who)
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
