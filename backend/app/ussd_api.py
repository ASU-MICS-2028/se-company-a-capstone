"""The USSD menu (#53): a patient with a button phone joins the queue, checks their ticket, or cancels it.

Africa's Talking posts once for each step of a session (contract, `ussdCallback`). `text` holds every input so far,
joined by `*`, wrong ones included. We answer in plain text: `CON ...` shows a screen and waits for a reply, `END ...`
shows a last screen and ends the session. English only, so there is no language screen (decision of 6 Dec).

    first screen            then                                  then
    1. Join the queue   ->  travel band, 1 to 4             ->    END: the new ticket
    2. Check my ticket  ->  CON: the ticket, 1. Cancel      ->    END: cancelled

Joining and cancelling are writes. Each runs at most once per session: its answer is stored under a key made from
the session id, as `Idempotency-Key` does for the board and the web page (NFR08).
"""

import hashlib
import logging
import os
import re
import string
from collections.abc import Callable
from datetime import datetime, timedelta, timezone
from typing import Annotated
from urllib.parse import parse_qsl

from fastapi import APIRouter, Depends, Request
from fastapi.responses import PlainTextResponse
from pydantic import BaseModel
from sqlalchemy.engine import Connection

from app import gateway, predictor, queue
from app.db import engine
from app.staff_api import run_once

log = logging.getLogger("twen.ussd")
router = APIRouter()

# Ghana keeps GMT (UTC+0) all year, with no daylight saving. A fixed zone needs no time zone database, which slim
# Docker images can lack (the app would then fail at start). PostgreSQL's own 'Africa/Accra' still sets the service day.
ACCRA = timezone(timedelta(0), "Africa/Accra")
MAX_LENGTH = 160  # contract: every reply, the CON or END prefix included
# Characters that are in both ASCII and the GSM 7-bit basic alphabet, so a screen never needs Unicode (which would
# cut the space to 70 characters) or GSM's extension table (two places each: ^ { } [ ] \ | ~). Backtick is in neither.
GSM_SAFE = frozenset(string.ascii_letters + string.digits + " \n!\"#%&'()*+,-./:;<=>?@_$")

# The contract's four travel bands, and each band's top in minutes (when to leave home, USE05; holdUntil uses the same).
BANDS = {"1": "under_15", "2": "15_30", "3": "30_60", "4": "over_60"}
BAND_TOP = {"under_15": 15, "15_30": 30, "30_60": 60, "over_60": 90}
# The contract's state table: a patient may cancel a waiting or notified ticket. Arrived and called are staff's.
PATIENT_CAN_CANCEL = ("waiting", "notified")

MENU = "1. Join the queue\n2. Check my ticket"
BAND_QUESTION = ("How long does it take you to get here, including waiting for transport?\n"
                 "1. Under 15 min\n2. 15-30 min\n3. 30-60 min\n4. Over 1 hour")
NO_TICKET = "END You have no ticket in the queue today. Dial again and choose 1 to join."
SORRY = "END Sorry, Twen has a problem right now. Please try again in a few minutes."


def clinic_id() -> str:
    """The one clinic this USSD code serves. Neither the contract nor the data model maps a `serviceCode` to a clinic,
    so it comes from the environment (decisions/2026-12-06-the-ussd-code-serves-one-clinic-set-in-config.md)."""
    return os.environ.get("TWEN_USSD_CLINIC_ID", "demo-opd")


async def form_fields(secret: str, request: Request) -> dict[str, str]:
    """Check the path secret, then read the form Africa's Talking posts.

    The secret comes first, so a caller without it never gets its body read. The form is read with Python's own
    parser: FastAPI's `Form` needs another package, and `keep_blank_values` keeps the empty `text` of the first step.
    This is async only because reading a body is; the route itself stays synchronous, like every other route.
    """
    gateway.check_secret(secret)
    return dict(parse_qsl((await request.body()).decode("utf-8", "replace"), keep_blank_values=True))


@router.post("/gateway/{secret}/ussd", operation_id="ussdCallback", response_class=PlainTextResponse)
def ussd_callback(request: Request, fields: Annotated[dict[str, str], Depends(form_fields)]) -> PlainTextResponse:
    """Always 200 with a screen, except 403 for a wrong secret. If anything fails, the patient reads a short apology:
    any other status makes the provider show its own network error instead
    (decisions/2026-12-06-ussd-failures-answer-200-with-an-apology.md). The log never gets the phone number."""
    try:
        screen = answer(request, fields)
    except Exception as exc:
        log.error("ussd: could not answer, so the patient got the apology (%s)", type(exc).__name__, exc_info=exc)
        screen = SORRY
    return PlainTextResponse(checked(screen))


def answer(request: Request, fields: dict[str, str]) -> str:
    session = fields.get("sessionId", "")
    phone = phone_number(fields.get("phoneNumber", ""))
    if not session or phone is None:
        log.warning("ussd: a request without a session id or a usable phone number")
        return SORRY
    screen, band, wrong = walk(fields.get("text", ""))
    clinic = clinic_id()
    if screen == "join":
        return once(request, clinic, session, "join", phone, band, lambda conn: join(conn, clinic, phone, band))
    if screen == "cancel":
        return once(request, clinic, session, "cancel", phone, None, lambda conn: cancel(conn, clinic, phone))
    with engine.begin() as conn:
        name = queue.clinic(conn, clinic)["name"]  # also a 404 (so the apology) if the clinic id is wrong
        queue.close_if_stale(conn, clinic)  # so a ticket left open from yesterday isn't shown as today's
        held = None if screen == "menu" else queue.active_ticket(conn, clinic, phone)
    if screen == "menu":
        return f"CON {'Please reply 1 or 2.' + chr(10) if wrong else ''}Twen: {plain(name)}\n{MENU}"
    if screen == "band":
        if held:  # one active ticket per phone (FR06): show it rather than ask
            return "END " + about(held, "You already have ticket")
        return f"CON {'Please reply 1 to 4.' + chr(10) if wrong else ''}{BAND_QUESTION}"
    return check_screen(held, wrong)


def walk(text: str) -> tuple[str, str | None, bool]:
    """Follow the inputs in order, as the patient moved through the screens, and return where they are now: the
    screen, the travel band they chose (for "join"), and whether their last input was wrong.

    A wrong input stays in `text`. After 1, then 9 (no such band), then 3, it is "1*9*3", so the inputs are read one
    by one, never by their position in the list.
    """
    screen, wrong = "menu", False
    for value in text.split("*") if text else []:
        value = value.strip()
        if screen == "menu" and value in ("1", "2"):
            screen, wrong = ("band" if value == "1" else "check"), False
        elif screen == "band" and value in BANDS:
            return "join", BANDS[value], False
        elif screen == "check" and value == "1":
            return "cancel", None, False
        else:
            wrong = True
    return screen, None, wrong


def phone_number(raw: str) -> str | None:
    """The caller's number in E.164, as tickets store it, or None if it isn't one.

    In a form body a bare + means a space, so `+233...` sent unencoded arrives as ` 233...`: the + goes back on.
    Not yet seen in the sandbox: whether Africa's Talking always sends the + (data model, open question 9).
    """
    phone = "".join(raw.split())
    if phone and not phone.startswith("+"):
        phone = "+" + phone
    return phone if re.fullmatch(r"\+[1-9][0-9]{7,14}", phone) else None


# --- The two writes, at most once per session -------------------------------------------------------------

class Step(BaseModel):
    """What a stored answer is matched on, besides the route. A session id sent again with another phone gets 422
    (so the apology), never the first patient's screen."""
    phone: str
    band: str | None


def once(request: Request, clinic: str, session: str, action: str, phone: str, band: str | None,
         work: Callable[[Connection], tuple[int, dict]]) -> str:
    """Run a join or a cancel once per session, through the same `run_once` the board's writes use.

    The key is the action and a SHA-256 of the session id, so a session id of any length fits the key column. A
    repeated step finds the key and gets the first screen back, even if the ticket has changed since (NFR08).
    """
    key = f"{action}:{hashlib.sha256(session.encode()).hexdigest()}"
    status, body = run_once(request, "ussd", clinic, key, Step(phone=phone, band=band), work)
    if isinstance(body, dict) and "screen" in body:
        return body["screen"]
    log.warning("ussd: the %s step answered %s with no screen", action, status)
    return SORRY


def join(conn: Connection, clinic: str, phone: str, band: str) -> tuple[int, dict]:
    """Runs under the clinic lock (run_once takes it), so a second join for the same phone waits, then finds the
    first one's ticket here instead of making another (FR06)."""
    held = queue.active_ticket(conn, clinic, phone)
    if held:
        return 200, {"screen": "END " + about(held, "You already have ticket")}
    ticket = queue.issue_ticket(conn, clinic, "ussd", "waiting", phone, band, "en", None)
    return 201, {"screen": "END " + about(ticket)}


def cancel(conn: Connection, clinic: str, phone: str) -> tuple[int, dict]:
    held = queue.active_ticket(conn, clinic, phone)
    if held is None:
        return 200, {"screen": NO_TICKET}
    if held["status"] not in PATIENT_CAN_CANCEL:  # it moved on since the last screen: show where it is now
        return 200, {"screen": "END " + about(held)}
    done = queue.move(conn, clinic, None, held["id"], "cancel", actor="patient")
    return 200, {"screen": f"END Ticket {done['code']} is cancelled. Dial again and choose 1 if you need to join."}


# --- Screens ----------------------------------------------------------------------------------------------

def check_screen(held: dict | None, wrong: bool) -> str:
    if held is None:
        return NO_TICKET
    if held["status"] not in PATIENT_CAN_CANCEL:
        return "END " + about(held)
    return f"CON {'Please reply 1 to cancel.' + chr(10) if wrong else ''}{about(held)}\n1. Cancel my ticket"


def about(t: dict, lead: str = "Ticket") -> str:
    """A ticket in a few short sentences: its code, its place in line and the expected time, then what to do.
    The numbers come first, in clock times, never one time alone (USE04)."""
    if t["status"] == "called":
        return f"{lead} {t['code']}. It is your turn. Go to the desk now."
    parts = [f"{lead} {t['code']}."]
    if t["position"] is not None:
        parts.append(f"{ordinal(t['position'])} in line.")
    if t["predictedWait"] is not None:
        parts.append(expected(t["predictedWait"]))
    if t["status"] == "waiting":
        leave = leave_home(t)
        if leave:
            parts.append(leave)
        parts.append("We will SMS you when to leave.")
    elif t["status"] == "notified":
        parts.append("Leave home now.")
        if t["holdUntil"]:
            parts.append(f"We hold your place until {clock(t['holdUntil'])}.")
    elif t["status"] == "arrived":
        parts.append("You are checked in. Please wait nearby.")
    return " ".join(parts)


def expected(wait: dict) -> str:
    """"Expected 10:30-11:00." A range that runs past midnight can't be shown as two clock times, and the midnight
    close cancels what is still open, so it says so instead."""
    start, end = local(wait["expectedFrom"]), local(wait["expectedTo"])
    today = predictor.now().astimezone(ACCRA).date()
    if end.date() == today:
        return f"Expected {clock(start)}-{clock(end)}."
    if start.date() == today:
        return f"Expected after {clock(start)}."
    return "You may not be seen today."


def leave_home(t: dict) -> str | None:
    """When to leave home (USE05): the start of the range minus the top of the travel band, so a patient who follows
    it is early, not late. The same rule as the web page (frontend/src/patient/travel.ts)."""
    wait, band = t["predictedWait"], t["travelBand"]
    if wait is None or band is None:
        return None
    start = local(wait["expectedFrom"])
    if start.date() != predictor.now().astimezone(ACCRA).date():
        return None
    leave = start - timedelta(minutes=BAND_TOP[band])
    if leave <= predictor.now():
        return "Leave home soon."  # the web page's "Leave soon": "leave now" waits for the come-now text
    return f"Leave home by {clock(leave)}."


def local(moment: str | datetime) -> datetime:
    return (datetime.fromisoformat(moment) if isinstance(moment, str) else moment).astimezone(ACCRA)


def clock(moment: str | datetime) -> str:
    return local(moment).strftime("%H:%M")


def ordinal(n: int) -> str:
    """1st, 2nd, 3rd, 4th ... 11th, 12th, 13th ... 21st, 22nd ... 111th."""
    suffix = "th" if n % 100 in (11, 12, 13) else {1: "st", 2: "nd", 3: "rd"}.get(n % 10, "th")
    return f"{n}{suffix}"


def plain(name: str, limit: int = 40) -> str:
    """A clinic name made safe for the menu: Twi letters become plain ones (Twɛn becomes Twen), anything else outside
    plain letters, digits and a little punctuation is dropped, and it is cut to `limit` characters."""
    name = re.sub(r"[^A-Za-z0-9 .,'&()/-]", "", name.translate(str.maketrans("ɛɔƐƆ", "eoEO")))
    return " ".join(name.split())[:limit].strip()


def checked(screen: str) -> str:
    """The last check on every reply: GSM-safe characters only, and at most 160 of them. The tests render every screen
    at its longest, so this should never change anything. If it does, the log says so and the patient still gets a
    screen the provider accepts."""
    safe = "".join(c if c in GSM_SAFE else "?" for c in screen)[:MAX_LENGTH]
    if safe != screen:
        log.error("ussd: a screen broke the length or character rule (%d characters)", len(screen))
    return safe
