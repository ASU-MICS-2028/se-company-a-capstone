"""The staff board's routes (#50). Each one is an operation in docs/architecture/openapi.yaml.

This file is the HTTP side only: who is asking (the staff token), Idempotency-Key, and turning answers into
responses. The queue rules and the SQL live in app/queue.py.
"""

import hashlib
import json
from collections.abc import Callable
from dataclasses import dataclass
from datetime import UTC, datetime
from typing import Annotated, Literal
from uuid import UUID

from fastapi import APIRouter, Depends, Header, Query, Request, Response
from fastapi.responses import JSONResponse
from pydantic import (
    AwareDatetime,
    BaseModel,
    ConfigDict,
    Field,
    StrictBool,
    StrictInt,
    StringConstraints,
    model_validator,
)
from sqlalchemy import text
from sqlalchemy.engine import Connection

from app import queue
from app.db import engine
from app.queue import ApiError

router = APIRouter()

TravelBand = Literal["under_15", "15_30", "30_60", "over_60"]
IdempotencyKey = Annotated[str | None, Header(alias="Idempotency-Key", min_length=1, max_length=128)]
OccurredAt = AwareDatetime | None  # v0.2.1: when staff tapped, from the board's clock (checked in queue.check_occurred)


# --- Request bodies, as the contract's schemas ----------------------------------------------------------

class DeskTicketInput(BaseModel):
    phone: Annotated[str, StringConstraints(pattern=r"^\+[1-9][0-9]{7,14}$")] | None = None
    travelBand: TravelBand | None = None
    language: Literal["en", "tw"]
    waitOffSite: bool = False
    # v0.2.1: the board sends its own id with every walk-in, online too (#77: one path). A walk-in made offline
    # also brings a code from the reserved block 901 to 999; online, the cloud numbers it.
    id: UUID | None = None
    code: Annotated[str, StringConstraints(pattern=r"^[A-Z]-9(0[1-9]|[1-9][0-9])$")] | None = None
    occurredAt: OccurredAt = None

    @model_validator(mode="after")
    def code_needs_an_id(self):
        if self.code is not None and self.id is None:
            raise ValueError("a code needs an id")
        return self

    @model_validator(mode="after")
    def no_local_zero_after_233(self):
        # +2330244000111 fits E.164 but is a Ghana number with its local 0 kept. The web join (+233 and nine digits)
        # stores the same patient as +233244000111, so accepting it would let one patient hold two tickets.
        if self.phone and self.phone.startswith("+2330"):
            raise ValueError("drop the 0 after +233")
        return self


class OverrideInput(BaseModel):
    reason: Literal["pregnant", "older_person", "disability", "emergency", "correction"]
    toPosition: StrictInt = Field(ge=1)  # strict: true, "1" and 1.0 are not integers in the contract
    note: str | None = Field(default=None, max_length=200)
    occurredAt: OccurredAt = None

    @model_validator(mode="after")
    def correction_needs_a_note(self):
        if self.reason == "correction" and not (self.note or "").strip():
            raise ValueError("a correction needs a note")
        if "\x00" in (self.note or ""):  # PostgreSQL text can't hold it
            raise ValueError("the note contains a NUL character")
        return self


class MoveInput(BaseModel):
    """The optional body of a ticket move (v0.2.1). No body and {} are the same request."""
    model_config = ConfigDict(extra="forbid")
    occurredAt: OccurredAt = None


class ClinicSettingsInput(BaseModel):
    model_config = ConfigDict(extra="forbid")
    # The default None is never validated, but an explicit null is refused: the contract says integer.
    staffOnDuty: StrictInt = Field(default=None, ge=0, le=50)
    graceMinutes: StrictInt = Field(default=None, ge=0, le=240)

    @model_validator(mode="after")
    def at_least_one_field(self):
        if not self.model_fields_set:
            raise ValueError("send staffOnDuty, graceMinutes or both")
        return self


class ServiceStatusInput(BaseModel):
    """Today's service (#54). A blank note is no note."""
    prescriberIn: StrictBool
    note: Annotated[str, StringConstraints(strip_whitespace=True, max_length=160)] | None = None

    @model_validator(mode="after")
    def clean_note(self):
        if "\x00" in (self.note or ""):  # PostgreSQL text can't hold it
            raise ValueError("the note contains a NUL character")
        self.note = self.note or None
        return self


# --- Who is asking, and what their role may do (#91) ----------------------------------------------------

# What each role may do (decisions/2026-12-16-staff-roles-and-login.md). Reading the board (queue, events, a ticket)
# needs only a valid token. Anything else answers 403. Users made before login (seeded tokens) are `admin`.
MAY = {
    "nurse": {"create", "arrived", "call", "seen", "no_show", "recall", "cancel", "override", "status"},
    "records": {"create", "arrived", "cancel"},
    "admin": {"create", "arrived", "call", "seen", "no_show", "recall", "cancel", "override", "status", "settings"},
}


@dataclass
class Staff:
    id: str
    clinic_id: str
    role: str = "admin"


def staff_user(authorization: Annotated[str | None, Header()] = None) -> Staff:
    """The staff user behind the bearer token: a session from POST /auth/login, or a seeded token from before login.
    Only each token's SHA-256 is stored, so we look that up."""
    scheme, _, token = (authorization or "").partition(" ")
    if scheme.lower() != "bearer" or not token:
        raise ApiError(401, "Missing or invalid staff token")
    with engine.connect() as conn:
        row = conn.execute(text("""
            select u.id, u.clinic_id, u.role from staff_users u
            where u.active and (u.token_sha256 = :h or exists (
              select 1 from staff_sessions s where s.token_sha256 = :h and s.staff_id = u.id and s.expires_at > now()))
        """), {"h": hashlib.sha256(token.encode()).digest()}).first()
    if row is None:
        raise ApiError(401, "Missing or invalid staff token")
    return Staff(row.id, row.clinic_id, row.role)


def may(staff: Staff, action: str) -> None:
    """403 if this staff user's role may not do `action` (MAY above)."""
    if action not in MAY[staff.role]:
        raise ApiError(403, "Not allowed for this role", f"The {staff.role} account can't do this.")


StaffUser = Annotated[Staff, Depends(staff_user)]


def own_clinic(clinic_id: str, staff: Staff) -> None:
    """A token works for its own clinic only. Another clinic answers 404, so a token can't probe what exists."""
    if clinic_id != staff.clinic_id:
        raise ApiError(404, "Clinic not found")


def ticket_uuid(ticketId: str) -> UUID:
    """A malformed ticket id is not found, like an unknown one (the contract lists no 422 here)."""
    try:
        return UUID(ticketId)
    except ValueError:
        raise ApiError(404, "Ticket not found") from None


TicketId = Annotated[UUID, Depends(ticket_uuid)]


def clinic_path(clinicId: str) -> str:
    """A clinic id PostgreSQL can't even compare (it has a NUL) is simply not found."""
    if "\x00" in clinicId:
        raise ApiError(404, "Clinic not found")
    return clinicId


ClinicId = Annotated[str, Depends(clinic_path)]


# --- Safe to repeat -------------------------------------------------------------------------------------

def respond(status: int, body) -> Response:
    if status == 204:
        return Response(status_code=204)
    media = "application/problem+json" if status >= 400 else "application/json"
    return JSONResponse(body, status_code=status, media_type=media)


def write(request: Request, scope: str, clinic_id: str, key: str | None, payload: BaseModel | None,
          work: Callable[[Connection], tuple[int, object]]) -> Response:
    """run_once, answered as JSON. The USSD menu (#53) calls run_once itself, because it answers in plain text."""
    return respond(*run_once(request, scope, clinic_id, key, payload, work))


def run_once(request: Request, scope: str, clinic_id: str, key: str | None, payload: BaseModel | None,
             work: Callable[[Connection], tuple[int, object]]) -> tuple[int, object]:
    """Run one write in one transaction, honouring Idempotency-Key (data model, Ticket moves and repeats).
    Returns the status and the body: the stored ones, if the key was used before.

    With a key, the request first claims it. A repeat with the same request gets the stored answer; the same key
    on a different request gets 422. Two copies at the same instant: the second waits on the first one's claim,
    then replays its answer. A key older than 24 hours is claimed afresh, so no clean-up job is needed yet.
    Any answer is stored, a 409 too, because a repeated key returns "the first response". A 429 is the exception:
    it says "try again later", so it is never stored, or the retry after the wait would get the 429 again.
    `scope` is the staff user's id, "web" for the patient page (data model open question 7), or "ussd".
    """
    # Every field, set or defaulted, so {"language": "en"} and {"language": "en", "phone": null} are one request.
    body = payload.model_dump_json() if payload else ""
    request_hash = hashlib.sha256(f"{request.method} {request.url.path}\n{body}".encode()).digest()
    with engine.begin() as conn:
        if key is not None:
            claimed = conn.execute(text("""
                insert into idempotency_keys as k (scope, key, request_hash) values (:scope, :key, :hash)
                on conflict (scope, key) do update
                  set request_hash = excluded.request_hash, status_code = null, response_body = null,
                      created_at = now()
                  where k.created_at < now() - interval '24 hours'
                returning k.key
            """), {"scope": scope, "key": key, "hash": request_hash}).first()
            if claimed is None:
                stored = conn.execute(text("""
                    select request_hash, status_code, response_body from idempotency_keys
                    where scope = :scope and key = :key
                """), {"scope": scope, "key": key}).one()
                if bytes(stored.request_hash) != request_hash:
                    raise ApiError(422, "Idempotency-Key reused", "This key was already used for a different request.")
                return stored.status_code, stored.response_body
        # Lock the clinic (and close an earlier day) before the savepoint, so a 409 below can't undo the close.
        queue.lock_clinic(conn, clinic_id)
        try:
            # A savepoint, so an answer like 409 undoes any half-done work but the key still records it.
            with conn.begin_nested():
                status, result = work(conn)
        except ApiError as exc:
            if exc.status == 429:
                raise  # rolls the whole transaction back, the key's claim included
            status, result = exc.status, exc.body
        if key is not None:
            conn.execute(text("""
                update idempotency_keys set status_code = :status, response_body = cast(:body as jsonb)
                where scope = :scope and key = :key
            """), {"status": status, "body": None if result is None else json.dumps(result),
                   "scope": scope, "key": key})
    return status, result


# --- Clinic ---------------------------------------------------------------------------------------------

@router.get("/clinics/{clinicId}", operation_id="getClinic")
def get_clinic(clinicId: ClinicId):
    with engine.begin() as conn:
        queue.close_if_stale(conn, clinicId)
        if conn.execute(text("select 1 from clinics where id = :c"), {"c": clinicId}).first():
            queue.texts_on_hold(conn, clinicId)  # so textsHeldSince is current, even with no poll since the board went quiet
        return queue.clinic(conn, clinicId)


@router.patch("/clinics/{clinicId}", operation_id="updateClinicSettings")
def update_clinic_settings(clinicId: ClinicId, body: ClinicSettingsInput, request: Request, staff: StaffUser,
                           key: IdempotencyKey = None):
    own_clinic(clinicId, staff)
    may(staff, "settings")
    changes = body.model_dump(exclude_unset=True)
    return write(request, staff.id, staff.clinic_id, key, body, lambda conn: (200, queue.update_settings(conn, clinicId, staff.id, changes)))


@router.put("/clinics/{clinicId}/status", operation_id="setServiceStatus")
def set_service_status(clinicId: ClinicId, body: ServiceStatusInput, request: Request, staff: StaffUser,
                       key: IdempotencyKey = None):
    own_clinic(clinicId, staff)
    may(staff, "status")
    return write(request, staff.id, staff.clinic_id, key, body, lambda conn: (200, queue.set_status(
        conn, clinicId, staff.id, body.prescriberIn, body.note)))


# --- Tickets and the queue ------------------------------------------------------------------------------

@router.post("/clinics/{clinicId}/tickets", operation_id="createTicket", status_code=201)
def create_ticket(clinicId: ClinicId, body: DeskTicketInput, request: Request, staff: StaffUser,
                  key: IdempotencyKey = None):
    own_clinic(clinicId, staff)
    may(staff, "create")
    return write(request, staff.id, staff.clinic_id, key, body, lambda conn: queue.create_desk_ticket(
        conn, clinicId, staff.id, body.phone, body.travelBand, body.language, body.waitOffSite, body.id, body.code,
        body.occurredAt))


@router.get("/clinics/{clinicId}/queue", operation_id="getQueue")
def get_queue(clinicId: ClinicId, staff: StaffUser, status: str | None = None):
    own_clinic(clinicId, staff)
    # The contract sends the filter comma-separated (style form, explode false): ?status=waiting,arrived
    wanted = tuple(status.split(",")) if status else queue.ACTIVE
    unknown = [s for s in wanted if s not in queue.STATUSES]
    if unknown:
        raise ApiError(422, "Validation failed", f"Unknown status: {', '.join(unknown)}.")
    with engine.begin() as conn:
        queue.close_if_stale(conn, clinicId)
        rows = queue.tickets(conn, clinicId, wanted)
    return {"clinicId": clinicId, "generatedAt": queue.iso(datetime.now(UTC)), "tickets": rows}


@router.post("/clinics/{clinicId}/queue/call-next", operation_id="callNext")
def call_next(clinicId: ClinicId, request: Request, staff: StaffUser, key: IdempotencyKey = None):
    own_clinic(clinicId, staff)
    may(staff, "call")

    def work(conn):
        called = queue.call_next(conn, clinicId, staff.id)
        return (204, None) if called is None else (200, called)

    return write(request, staff.id, staff.clinic_id, key, None, work)


@router.get("/clinics/{clinicId}/events", operation_id="listEvents")
def list_events(clinicId: ClinicId, staff: StaffUser, after: Annotated[int | None, Query(ge=0)] = None,
                limit: Annotated[int, Query(ge=1, le=500)] = 100, pending: Annotated[int | None, Query(ge=0)] = None):
    own_clinic(clinicId, staff)
    with engine.begin() as conn:
        queue.close_if_stale(conn, clinicId)
        if pending is not None:  # only the front desk's board sends it (v0.2.1)
            queue.record_board_poll(conn, clinicId, pending)
        queue.texts_on_hold(conn, clinicId)  # any board's poll notices the front desk going quiet
        return {"events": queue.events(conn, clinicId, after, limit)}


@router.get("/tickets/{ticketId}", operation_id="getTicket")
def get_ticket(ticket_id: TicketId, staff: StaffUser):
    with engine.begin() as conn:
        queue.close_if_stale(conn, staff.clinic_id)
        return queue.ticket(conn, staff.clinic_id, ticket_id)


def move_route(name: str):
    def route(ticket_id: TicketId, request: Request, staff: StaffUser, key: IdempotencyKey = None,
              body: MoveInput | None = None):
        body = body or MoveInput()
        may(staff, name)
        return write(request, staff.id, staff.clinic_id, key, body, lambda conn: (200, queue.move(
            conn, staff.clinic_id, staff.id, ticket_id, name, body.occurredAt)))
    return route


for path, name, operation in [("arrived", "arrived", "markArrived"), ("seen", "seen", "markSeen"),
                              ("no-show", "no_show", "markNoShow"), ("recall", "recall", "recallTicket"),
                              ("cancel", "cancel", "cancelTicket"), ("call", "call", "callTicket")]:
    router.add_api_route(f"/tickets/{{ticketId}}/{path}", move_route(name), methods=["POST"], operation_id=operation)


@router.post("/tickets/{ticketId}/override", operation_id="overridePosition")
def override_position(ticket_id: TicketId, body: OverrideInput, request: Request, staff: StaffUser,
                      key: IdempotencyKey = None):
    may(staff, "override")
    return write(request, staff.id, staff.clinic_id, key, body, lambda conn: (200, queue.override(
        conn, staff.clinic_id, staff.id, ticket_id, body.reason, body.toPosition, body.note, body.occurredAt)))
