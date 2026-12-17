"""The "come now" SMS worker (#52): `python -m app.worker`, a separate process next to the API.

Every POLL_SECONDS it does two things (decisions/2026-11-24-outbox-worker-is-a-separate-polling-process.md):

1. **Queue.** For each clinic whose texts are not on hold (`queue.texts_on_hold`, v0.2.1), a `waiting` ticket with a
   phone is moved to `notified` once the earliest predicted wait is within its travel time, or once it is next in
   line (a place no further back than the staff on duty), and its message row is
   inserted in the same transaction (the transactional outbox). The guarded move means each ticket is texted once.
2. **Send.** It claims one due message at a time (`skip locked`, so two workers never take the same row), sends it
   through the class gateway (`app/sms.py`) with no transaction open, and records the result in a second transaction. A failed send is retried
   with backoff, MAX_ATTEMPTS in all. A message whose ticket moved on (arrived, cancelled) before it went out is
   marked failed and never sent (data model, open question 10).

Delivery is at least once, not exactly once: a crash after the gateway accepts a message but before our commit sends it
again on the next claim. Delivery reports (`delivered`) are not handled yet: the class gateway offers
none, so a sent message stays `sent`.
"""

import logging
import os
import time
from datetime import timedelta

from sqlalchemy import text
from sqlalchemy.engine import Connection, Row

from app import queue, sms, ussd_api
from app.db import engine

log = logging.getLogger("twen.worker")

POLL_SECONDS = 2
MAX_ATTEMPTS = 5
FIRST_RETRY = timedelta(seconds=30)  # then 1, 2 and 4 minutes
CLAIM_FOR = timedelta(minutes=2)  # a claimed message isn't due again until then, so no other worker takes it
# Clean-up (#107). Phones on closed tickets go after PHONE_DAYS, as the 30-day decision of 3 Dec says
# (decisions/2026-12-03-keep-phone-numbers-30-days-then-remove-them.md). Idempotency keys go after KEY_HOURS:
# no client repeats a request a day later (data model, open question 7).
PHONE_DAYS = int(os.environ.get("TWEN_PHONE_DAYS", "30"))
KEY_HOURS = 24
CLEAN_EVERY_SECONDS = 3600

# The contract's travel bands and the top of each, in minutes (as holdUntil uses them).
BAND_TOP = {"under_15": 15, "15_30": 30, "30_60": 60, "over_60": 90}


SMS_LENGTH = 160  # one text in the GSM 7-bit alphabet


def body(code: str, clinic_name: str, status: tuple[bool, str | None] | None = None) -> str:
    """The text, in plain GSM characters (no "ɛ"), one SMS (160) for a clinic name up to 30 characters. English only
    (decision of 3 Dec). It is the only text a patient gets, so it carries the purpose notice that SEC12 requires
    (decisions/2026-12-03-purpose-notice-on-the-web-page-and-in-the-first-text.md): USSD and desk patients never see
    the web page's notice. When staff have set the prescriber away today (#54), it says "Doctor away today." and the
    notice is shortened to make room. Staff's note is left out of the text (it is on the USSD menu), so neither the
    notice nor the away line is ever cut."""
    name = ussd_api.plain(clinic_name)
    if status and not status[0]:
        return (f"Twen: come now. Ticket {code} at {name}. Doctor away today. Show this at the desk. "
                "Number kept for this visit only, deleted in 30 days.")
    return (f"Twen: come now. Ticket {code} at {name}. Show this text at the desk. "
            "We keep your number only for this visit and delete it after 30 days.")


def queue_due(conn: Connection, clinic_id: str) -> int:
    """Move every waiting ticket whose turn is near to `notified` and queue its text. Returns how many."""
    queue.lock_clinic(conn, clinic_id)
    if queue.texts_on_hold(conn, clinic_id):
        return 0
    name = conn.execute(text("select name from clinics where id = :c"), {"c": clinic_id}).scalar_one()
    status = queue.service_line(conn, clinic_id)
    stats = queue.rates(conn, clinic_id)
    rows = conn.execute(text(queue.TICKETS_SQL.format(
        where="t.status = 'waiting' and t.phone is not null and t.travel_band is not null")),
        {"clinic_id": clinic_id}).all()
    queued = 0
    for r, wait in zip(rows, queue.predicted_waits(rows, stats), strict=True):
        # Next in line always gets the text: the learned model's range never starts below about 23 minutes, so on
        # the wait alone an "under 15" patient at the front would never be told to come.
        next_up = r.position is not None and r.position <= stats["staff"]
        if wait is None or (wait["lowMinutes"] > BAND_TOP[r.travel_band] and not next_up):
            continue
        moved = conn.execute(text("""
            update tickets set status = 'notified', notified_at = now()
            where id = :id and status = 'waiting' returning id
        """), {"id": r.id}).first()
        if moved is None:
            continue
        queue.append_event(conn, clinic_id, "notified", str(r.id), None, {})
        conn.execute(text("""
            insert into sms_outbox (clinic_id, ticket_id, event_type, event_seq, body)
            select :c, :t, 'notified', last_event_seq, :body from clinics where id = :c
        """), {"c": clinic_id, "t": r.id, "body": body(f"{r.ticket_prefix}-{r.number:03d}", name, status)})
        queued += 1
    return queued


CLAIM_SQL = """
select o.id, o.clinic_id, o.body, o.attempts, t.phone, t.status as ticket_status
from sms_outbox o join tickets t on t.id = o.ticket_id
where o.status = 'queued' and o.next_attempt_at <= now()
  and not exists (select 1 from board_presence b where b.clinic_id = o.clinic_id and b.texts_held_since is not null)
order by o.next_attempt_at, o.id
limit 1
for no key update of o skip locked
"""


def claim() -> Row | None:
    """Take one due message, pushing its next try ahead so no other worker takes it while this one sends."""
    with engine.begin() as conn:
        row = conn.execute(text(CLAIM_SQL)).first()
        if row is not None:
            conn.execute(text("update sms_outbox set next_attempt_at = now() + :d where id = :id"),
                         {"d": CLAIM_FOR, "id": row.id})
        return row


def record(msg: Row, job_id: str | None = None, error: str | None = None, give_up: bool = False) -> None:
    """Store a send's result. Lock order as everywhere: the clinic, then the message, then the ticket."""
    with engine.begin() as conn:
        queue.lock_clinic(conn, msg.clinic_id)
        attempts = msg.attempts + 1
        if error is None:
            status, next_at = "sent", None
        elif give_up or attempts >= MAX_ATTEMPTS:
            status, next_at = "failed", None
        else:
            status, next_at = "queued", FIRST_RETRY * 2 ** (attempts - 1)
        ticket_id = conn.execute(text("""
            update sms_outbox set status = :s, attempts = :a, last_error = :e, updated_at = now(),
              provider_message_id = coalesce(:job, provider_message_id),
              next_attempt_at = now() + cast(:next as interval)  -- null when there is no next try
            where id = :id returning ticket_id
        """), {"s": status, "a": attempts, "e": error, "job": job_id or None, "next": next_at, "id": msg.id}).scalar_one()
        if status == "sent":  # holdUntil counts from sending, so a late text never costs the patient time
            conn.execute(text("""
                update tickets t set hold_until = now() + make_interval(mins => c.grace_minutes + case t.travel_band
                  when 'under_15' then 15 when '15_30' then 30 when '30_60' then 60 else 90 end)
                from clinics c where t.id = :t and c.id = t.clinic_id and t.hold_until is null
            """), {"t": ticket_id})
        if status != "queued":
            queue.append_event(conn, msg.clinic_id, "sms_updated", str(ticket_id), None, {"smsStatus": status})


def send_one(msg: Row) -> None:
    if msg.ticket_status != "notified" or msg.phone is None:
        record(msg, error="ticket moved on before the text went out", give_up=True)
        return
    try:
        job_id = sms.send(msg.phone, msg.body)
    except sms.SmsError as e:
        log.warning("worker: message %s not sent: %s", msg.id, e)  # never the phone number
        record(msg, error=str(e))
        return
    record(msg, job_id=job_id)
    log.info("worker: message %s sent", msg.id)


def tick() -> None:
    """One round: queue what is due in every clinic, then send every due message."""
    with engine.connect() as conn:
        clinics = conn.execute(text("select id from clinics order by id")).scalars().all()
    for clinic_id in clinics:
        with engine.begin() as conn:
            queue_due(conn, clinic_id)
    while (msg := claim()) is not None:
        send_one(msg)


def clean_up(conn: Connection) -> tuple[int, int]:
    """Blank the phone on closed tickets older than PHONE_DAYS and delete old idempotency keys. Returns both counts.
    Only closed tickets: an active ticket still needs its phone for the text. The rows are days old and closed, so no
    request locks them, and the clinic lock is not needed."""
    phones = conn.execute(text("""
        update tickets set phone = null
        where phone is not null and closed_at is not null
          and service_day < (now() at time zone 'Africa/Accra')::date - :days
    """), {"days": PHONE_DAYS}).rowcount
    keys = conn.execute(text("delete from idempotency_keys where created_at < now() - make_interval(hours => :h)"),
                        {"h": KEY_HOURS}).rowcount
    return phones, keys


def main() -> None:
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(name)s %(message)s")
    log.info("worker: started, polling every %ss", POLL_SECONDS)
    cleaned_at = None
    while True:
        try:
            tick()
            if cleaned_at is None or time.monotonic() - cleaned_at >= CLEAN_EVERY_SECONDS:
                with engine.begin() as conn:
                    phones, keys = clean_up(conn)
                log.info("worker: clean-up removed %s phones and %s idempotency keys", phones, keys)
                cleaned_at = time.monotonic()
        except Exception:  # one bad round (database restart) must not stop the worker
            log.exception("worker: round failed")
        time.sleep(POLL_SECONDS)


if __name__ == "__main__":
    main()
