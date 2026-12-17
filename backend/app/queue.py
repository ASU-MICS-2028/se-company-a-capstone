"""The queue's core: the state table and every query on the queue tables.

The SQL comes from docs/architecture/data-model.md, where a check script proves it on PostgreSQL 16.
Each function takes an open connection and runs inside the caller's transaction, so a request's writes,
its event and its stored Idempotency-Key answer commit together or not at all.
"""

import json
import os
from datetime import UTC, datetime, timedelta

from sqlalchemy import text
from sqlalchemy.engine import Connection, Row
from sqlalchemy.exc import IntegrityError

from app import predictor

ACTIVE = ("waiting", "notified", "arrived", "called")
IN_LINE = ("waiting", "notified", "arrived")  # the tickets that have a position
STATUSES = (*ACTIVE, "seen", "no_show", "cancelled")
NORMAL_PATH = ("waiting", "notified", "arrived", "called", "seen")

# The contract's state table: move -> (states it can leave from, the state it goes to, the event it logs).
MOVES = {
    "arrived": ({"waiting", "notified"}, "arrived", "arrived"),
    "seen": ({"called"}, "seen", "seen"),
    "no_show": ({"notified", "called"}, "no_show", "no_show"),
    "cancel": ({"waiting", "notified", "arrived"}, "cancelled", "cancelled"),
    "recall": ({"called"}, "arrived", "recalled"),
    "call": ({"arrived"}, "called", "called"),  # v0.2.1: the offline board's replay of a call, on its chosen ticket
}
# A patient may cancel a waiting or notified ticket. Arrived and called are staff's.
PATIENT_CAN_CANCEL = ("waiting", "notified")
STAMP = {"arrived": "arrived_at", "called": "called_at"}  # the step time a move sets; the closing moves set closed_at
CLOCK_LEEWAY = timedelta(minutes=1)  # how far ahead of the server a board's occurredAt may be (decision, #76)
QUIET_FOR = timedelta(minutes=2)  # the front desk board silent this long holds new "come now" texts

# PR #56: before the day's first consultation ends, the mean service time is 17.5 minutes (survey F9: 10 to 25).
DEFAULT_SERVICE_MINUTES = float(os.environ.get("TWEN_DEFAULT_SERVICE_MINUTES", "17.5"))
MEAN_OVER_LAST = 20  # consultations averaged for meanServiceMinutes; #51 may change it
# The port promises a mean above 0, but a consultation closed seconds after the call (a demo tap-through) averages to
# 0.0. Below one minute is not a real consultation, so the predictor never sees less (#51).
MIN_SERVICE_MINUTES = 1.0
WEB_TICKETS_PER_DAY = int(os.environ.get("TWEN_WEB_TICKETS_PER_DAY", "300"))  # per clinic; desk and USSD still work


DAY_FULL = "urn:twen:problem:day-full"  # the cloud has issued ticket 900 today (contract v0.2.6)


class ApiError(Exception):
    """An answer the contract defines, sent as application/problem+json (RFC 9457)."""

    def __init__(self, status: int, title: str, detail: str | None = None, headers: dict | None = None, **extra):
        super().__init__(title)
        self.status = status
        self.headers = headers or {}
        self.body = {"type": "about:blank", "title": title, "status": status}
        if detail:
            self.body["detail"] = detail
        self.body.update(extra)


def is_repeat(move: str, current: str) -> bool:
    """True if the ticket already made this move, so the answer is 200 with the ticket unchanged.

    Already in the target state counts for every move. Past it on the normal path counts too, except for recall:
    `called` is past `arrived`, so that half of the rule would turn every recall into a no-op (plan, reading 1).
    """
    target = MOVES[move][1]
    if current == target:
        return True
    if move == "recall" or current not in NORMAL_PATH or target not in NORMAL_PATH:
        return False
    return NORMAL_PATH.index(current) > NORMAL_PATH.index(target)


# --- Reading ---------------------------------------------------------------------------------------------

TICKETS_SQL = """
with line as (
  select id, row_number() over w as position,
    count(*) filter (where status = 'arrived') over (w rows between unbounded preceding and 1 preceding) as arrived_ahead
  from tickets
  where clinic_id = :clinic_id and status in ('waiting', 'notified', 'arrived')
  window w as (order by queue_key, id)
)
select t.*, c.ticket_prefix, line.position, line.arrived_ahead, o.status as sms_status, o.updated_at as sms_updated_at
from tickets t
join clinics c on c.id = t.clinic_id
left join line on line.id = t.id
left join sms_outbox o on o.ticket_id = t.id  -- at most one: a ticket is notified once (data model, outbox key)
where t.clinic_id = :clinic_id and {where}
order by t.queue_key, t.id
"""


def tickets(conn: Connection, clinic_id: str, statuses: tuple[str, ...] = ACTIVE) -> list[dict]:
    """Tickets in calling order. Positions are counted over the whole line first, then the filter applies."""
    # Today's tickets only (Accra), so a closed status lists today's, not every day's. Open tickets are all today's
    # anyway: the midnight close (#75) has cancelled the rest.
    sql = TICKETS_SQL.format(
        where="t.status = any(:statuses) and t.service_day = (now() at time zone 'Africa/Accra')::date")
    rows = conn.execute(text(sql), {"clinic_id": clinic_id, "statuses": list(statuses)}).all()
    stats = rates(conn, clinic_id)
    return [ticket_json(r, stats, w) for r, w in zip(rows, predicted_waits(rows, stats), strict=True)]


def ticket(conn: Connection, clinic_id: str, ticket_id) -> dict:
    """One ticket of this clinic. A ticket of another clinic is not found, like an unknown one."""
    row = conn.execute(text(TICKETS_SQL.format(where="t.id = :ticket_id")),
                       {"clinic_id": clinic_id, "ticket_id": ticket_id}).first()
    if row is None:
        raise ApiError(404, "Ticket not found")
    stats = rates(conn, clinic_id)
    return ticket_json(row, stats, predicted_wait(row, stats))


MEAN_MINUTES_SQL = """
  (select avg(extract(epoch from s.closed_at - s.called_at)) / 60 from (
     select closed_at, called_at from tickets t
     where t.clinic_id = c.id and t.status = 'seen' and t.service_day = (now() at time zone 'Africa/Accra')::date
     order by closed_at desc limit :n) s) as mean_minutes"""


def mean_minutes(row: Row) -> float:
    return DEFAULT_SERVICE_MINUTES if row.mean_minutes is None else round(float(row.mean_minutes), 1)


def rates(conn: Connection, clinic_id: str) -> dict:
    """The clinic's half of a predictor snapshot, read once per request and shared by every ticket in it.

    The two hourly counts come from tickets, not events: a ticket issued is a `joined` event and a ticket closed as
    seen is a `seen` event, one for one, and the tickets table has indexes for both.
    """
    row = conn.execute(text(f"""
        select c.staff_on_duty, {MEAN_MINUTES_SQL},
          (select count(*) from tickets t where t.clinic_id = c.id and t.status = 'seen'
             and t.closed_at > now() - interval '60 minutes') as seen_last_hour,
          (select count(*) from tickets t where t.clinic_id = c.id
             and t.service_day = (now() at time zone 'Africa/Accra')::date
             and t.issued_at > now() - interval '60 minutes') as joined_last_hour
        from clinics c where c.id = :clinic_id
    """), {"clinic_id": clinic_id, "n": MEAN_OVER_LAST}).one()
    return {"staff": row.staff_on_duty, "mean": max(mean_minutes(row), MIN_SERVICE_MINUTES), "seen": row.seen_last_hour,
            "joined": row.joined_last_hour, "at": predictor.now()}


def predicted_wait(r: Row, stats: dict) -> dict | None:
    """The contract's WaitRange, or null when no staff are on duty or the ticket has no place in line."""
    return predicted_waits([r], stats)[0]


def predicted_waits(rows: list[Row], stats: dict) -> list[dict | None]:
    """predicted_wait for a whole list, asking the predictor once (the learned model is slow one ticket at a time)."""
    placed = [r for r in rows if r.position is not None and stats["staff"] > 0]
    ranges = dict(zip((r.id for r in placed), predictor.predict_many([predictor.QueueSnapshot(
        r.position, r.arrived_ahead, stats["staff"], stats["mean"], stats["seen"], stats["joined"], stats["at"])
        for r in placed]), strict=True))
    return [None if (w := ranges.get(r.id)) is None else {
        "lowMinutes": w.low_minutes, "highMinutes": w.high_minutes,
        "expectedFrom": iso(stats["at"] + timedelta(minutes=w.low_minutes)),
        "expectedTo": iso(stats["at"] + timedelta(minutes=w.high_minutes)), "method": w.method} for r in rows]


def clinic(conn: Connection, clinic_id: str) -> dict:
    row = conn.execute(text(f"""
        select c.*,
          (select count(*) from tickets t
             where t.clinic_id = c.id and t.status in ('waiting', 'notified', 'arrived')) as waiting_count,
          {MEAN_MINUTES_SQL},
          case when (b.last_seen_at at time zone 'Africa/Accra')::date = (now() at time zone 'Africa/Accra')::date
               then b.last_seen_at end as board_last_seen_at,
          b.texts_held_since, ss.prescriber_in, ss.note as status_note, ss.updated_at as status_updated_at
        from clinics c left join board_presence b on b.clinic_id = c.id
          left join service_status ss on ss.clinic_id = c.id  -- today's only: yesterday's "away" is not today's
            and (ss.updated_at at time zone 'Africa/Accra')::date = (now() at time zone 'Africa/Accra')::date
        where c.id = :clinic_id
    """), {"clinic_id": clinic_id, "n": MEAN_OVER_LAST}).first()
    if row is None:
        raise ApiError(404, "Clinic not found")
    mean = mean_minutes(row)
    return {
        "id": row.id,
        "name": row.name,
        "ticketPrefix": row.ticket_prefix,
        "staffOnDuty": row.staff_on_duty,
        "graceMinutes": row.grace_minutes,
        "meanServiceMinutes": mean,
        "waitingCount": row.waiting_count,
        "status": None if row.prescriber_in is None else {
            "prescriberIn": row.prescriber_in, "note": row.status_note, "updatedAt": iso(row.status_updated_at)},
        "boardLastSeenAt": iso(row.board_last_seen_at),
        "textsHeldSince": iso(row.texts_held_since),
    }


def events(conn: Connection, clinic_id: str, after: int | None, limit: int) -> list[dict]:
    """Events in seq order. Without `after`, the latest page, still oldest first."""
    if after is None:
        sql = "select * from (select * from events where clinic_id = :c order by seq desc limit :n) e order by seq"
    else:
        sql = "select * from events where clinic_id = :c and seq > :after order by seq limit :n"
    rows = conn.execute(text(sql), {"c": clinic_id, "after": after, "n": limit}).all()
    return [
        {"seq": r.seq, "type": r.type, "ticketId": str(r.ticket_id) if r.ticket_id else None, "at": iso(r.at),
         "actor": r.actor, "actorId": r.actor_id, "data": r.data}
        for r in rows
    ]


def ticket_json(r: Row, stats: dict, wait: dict | None) -> dict:
    return {
        "id": str(r.id),
        "code": f"{r.ticket_prefix}-{r.number:03d}",
        "clinicId": r.clinic_id,
        "channel": r.channel,
        "status": r.status,
        "position": r.position,
        "phoneMasked": mask(r.phone),
        "travelBand": r.travel_band,
        "language": r.language,
        "predictedWait": wait,
        "smsStatus": r.sms_status,
        "smsUpdatedAt": iso(r.sms_updated_at),
        "holdUntil": iso(r.hold_until),
        "issuedAt": iso(r.issued_at),
        "notifiedAt": iso(r.notified_at),
        "arrivedAt": iso(r.arrived_at),
        "calledAt": iso(r.called_at),
        "closedAt": iso(r.closed_at),
        "overridden": r.overridden,
    }


def mask(phone: str | None) -> str | None:
    """The contract's rule: +233244000111 becomes +233 24*****11."""
    if phone is None:
        return None
    return f"{phone[:4]} {phone[4:6]}{'*' * (len(phone) - 8)}{phone[-2:]}"


def iso(moment: datetime | None) -> str | None:
    return None if moment is None else moment.astimezone(UTC).isoformat().replace("+00:00", "Z")


# --- Writing ---------------------------------------------------------------------------------------------

def append_event(conn: Connection, clinic_id: str, type_: str, ticket_id, staff_id: str | None, data: dict,
                 actor: str | None = None) -> None:
    """Take the clinic's next seq and log the event. The counter row stays locked until commit, so a higher seq
    always commits after a lower one and the board's `after=` poll never skips an event (data model, Event seq).
    With no staff user, the actor is the system (the midnight close), unless the caller says patient (a web join)."""
    conn.execute(text("""
        with s as (
          update clinics set last_event_seq = last_event_seq + 1
          where id = :clinic_id
          returning id, last_event_seq
        )
        insert into events (clinic_id, seq, type, ticket_id, actor, actor_id, data)
        select s.id, s.last_event_seq, :type, cast(:ticket_id as uuid), :actor, :actor_id, cast(:data as jsonb)
        from s
    """), {"clinic_id": clinic_id, "type": type_, "ticket_id": ticket_id, "actor_id": staff_id,
           "actor": actor or ("staff" if staff_id else "system"), "data": json.dumps(data)})


def lock_clinic(conn: Connection, clinic_id: str) -> None:
    """Every write starts here: lock the clinic's row, then close any ticket left open from an earlier day.

    That includes the patient channels (web #59, USSD #53) and the worker. A path that skips it would refuse a
    patient whose ticket from yesterday is still open (#75). So each function below locks for itself. staff_api.write
    locks too, because the close has to happen before its savepoint; locking twice in one transaction is harmless.

    One lock order everywhere, clinic first and then the ticket, so two writes can't deadlock. Writes for one
    clinic take turns from here to their commit. Every write already waited at the clinic row to log its event,
    so this costs nothing new, and it means call-next never meets a ticket another write has locked
    (decisions/2026-12-01-every-write-locks-the-clinic-first.md).
    """
    if conn.execute(text("select 1 from clinics where id = :c for no key update"), {"c": clinic_id}).first() is None:
        raise ApiError(404, "Clinic not found")
    close_previous_days(conn, clinic_id)


def close_previous_days(conn: Connection, clinic_id: str) -> None:
    """Cancel every ticket still open from an earlier day, as a system event with reason end_of_day (#75).

    It runs at the start of the first write (or read) after midnight, so no request ever sees yesterday's queue.
    closed_at is the end of the ticket's own day, not the moment of that request, which may be hours later. The
    event's `at` is still the server's time, like every event's. Needs the clinic lock (lock_clinic).
    """
    closed = conn.execute(text("""
        update tickets set status = 'cancelled',
          closed_at = (service_day + 1)::timestamp at time zone 'Africa/Accra'
        where clinic_id = :c and status in ('waiting', 'notified', 'arrived', 'called')
          and service_day < (now() at time zone 'Africa/Accra')::date
        returning id
    """), {"c": clinic_id}).scalars().all()
    for ticket_id in closed:
        append_event(conn, clinic_id, "cancelled", ticket_id, None, {"reason": "end_of_day"})


def close_if_stale(conn: Connection, clinic_id: str) -> None:
    """For reads: take the clinic lock and close the old tickets only if an earlier day's ticket is still open."""
    stale = conn.execute(text("""
        select exists (select 1 from tickets
          where clinic_id = :c and status in ('waiting', 'notified', 'arrived', 'called')
            and service_day < (now() at time zone 'Africa/Accra')::date)
    """), {"c": clinic_id}).scalar()
    if stale:
        lock_clinic(conn, clinic_id)


def create_desk_ticket(conn: Connection, clinic_id: str, staff_id: str, phone: str | None,
                       travel_band: str | None, language: str, wait_off_site: bool, offline_id=None,
                       offline_code: str | None = None, occurred_at: datetime | None = None) -> tuple[int, dict]:
    """A desk ticket: 201 and the new ticket. A replayed walk-in whose `id` exists is 200 and that ticket.

    The board sends its own `id` with every walk-in (#77). With a `code` it was made offline (901 to 999); without
    one, the cloud gives it the day's next number and keeps the board's id.
    """
    if wait_off_site and not (phone and travel_band):
        raise ApiError(422, "Validation failed", "waitOffSite needs a phone and a travelBand.")
    status = "waiting" if wait_off_site else "arrived"
    if offline_id is None:
        check_occurred(conn, clinic_id, occurred_at)
        return 201, issue_ticket(conn, clinic_id, "desk", status, phone, travel_band, language, staff_id, occurred_at)
    lock_clinic(conn, clinic_id)
    owner = conn.execute(text("select clinic_id from tickets where id = :id"), {"id": offline_id}).scalar()
    if owner == clinic_id:
        return 200, ticket(conn, clinic_id, offline_id)  # a replay: harmless even without its key
    if owner is not None:
        raise ApiError(422, "Validation failed", "This id is already used.")
    if offline_code is None:  # made online: the cloud's next number, the board's id
        check_occurred(conn, clinic_id, occurred_at)
        return 201, issue_ticket(conn, clinic_id, "desk", status, phone, travel_band, language, staff_id, occurred_at,
                                 offline_id)
    prefix, _, number = offline_code.partition("-")
    if prefix != conn.execute(text("select ticket_prefix from clinics where id = :c"), {"c": clinic_id}).scalar():
        raise ApiError(422, "Validation failed", f"The code must use this clinic's prefix, not {prefix}.")
    check_occurred(conn, clinic_id, occurred_at)
    return 201, issue_ticket(conn, clinic_id, "desk", status, phone, travel_band, language, staff_id, occurred_at,
                             offline_id, int(number))


def create_web_ticket(conn: Connection, clinic_id: str, phone: str, travel_band: str, language: str) -> dict:
    """A patient joins from the web page (#59): like a USSD ticket, it waits off site for the "come now" SMS.
    The number isn't verified, so a 409 says nothing about the ticket it already holds."""
    lock_clinic(conn, clinic_id)
    issued = conn.execute(text("""
        select count(*) from tickets
        where clinic_id = :c and channel = 'web' and service_day = (now() at time zone 'Africa/Accra')::date
    """), {"c": clinic_id}).scalar_one()
    if issued >= WEB_TICKETS_PER_DAY:
        raise ApiError(429, "Too many requests", "The clinic has taken all its web tickets for today. Dial the USSD "
                       "code or come to the desk.", headers={"Retry-After": str(seconds_to_accra_midnight(conn))})
    return public_json(issue_ticket(conn, clinic_id, "web", "waiting", phone, travel_band, language, None))


def seconds_to_accra_midnight(conn: Connection) -> int:
    return conn.execute(text("""
        select ceil(extract(epoch from
          (((now() at time zone 'Africa/Accra')::date + 1)::timestamp at time zone 'Africa/Accra') - now()))::int
    """)).scalar_one()


OFFLINE_INSERT = """
    insert into tickets (id, clinic_id, number, channel, status, phone, travel_band, language, issued_at, queue_key,
                         arrived_at)
    select :id, :clinic_id, :number, :channel, :status, :phone, :travel_band, :language, t.at,
           extract(epoch from t.at), case when :arrived then t.at end
    from (select coalesce(cast(:issued as timestamptz), now()) as at) t
    returning id
"""

def issue_ticket(conn: Connection, clinic_id: str, channel: str, status: str, phone: str | None,
                 travel_band: str | None, language: str, staff_id: str | None, issued_at: datetime | None = None,
                 offline_id=None, offline_number: int | None = None) -> dict:
    """Take the day's next number and insert the ticket. Desk, web (and later USSD, #53) all come through here.

    A walk-in from the board brings its own id (v0.2.1). One made offline also brings its number (901 to 999)
    and skips the counter. `issued_at` is
    when the tap happened; it also sets the ticket's place in line, so a walk-in made offline at 10:42 stands
    behind someone who joined at 10:41, not behind everyone who joined during the outage.
    """
    lock_clinic(conn, clinic_id)
    try:
        # A savepoint: if the phone already has a ticket, only this insert (and its counter step) rolls back.
        with conn.begin_nested():
            if offline_number is not None:
                ticket_id = conn.execute(text(OFFLINE_INSERT), {
                    "id": offline_id, "clinic_id": clinic_id, "number": offline_number, "channel": channel,
                    "status": status, "phone": phone, "travel_band": travel_band, "language": language,
                    "issued": issued_at, "arrived": status == "arrived"}).scalar_one()
            else:
                ticket_id = conn.execute(text("""
                with n as (
                  insert into ticket_counters as c (clinic_id, service_day, last_number)
                  values (:clinic_id, (now() at time zone 'Africa/Accra')::date, 1)
                  on conflict (clinic_id, service_day) do update set last_number = c.last_number + 1
                  returning last_number
                )
                insert into tickets (id, clinic_id, number, channel, status, phone, travel_band, language, issued_at,
                                     queue_key, arrived_at)
                select coalesce(cast(:id as uuid), gen_random_uuid()), :clinic_id, n.last_number, :channel, :status, :phone, :travel_band, :language, t.at,
                       extract(epoch from t.at), case when :arrived then t.at end
                from n, (select coalesce(cast(:issued as timestamptz), now()) as at) t
                returning id
                """), {"id": offline_id, "clinic_id": clinic_id, "channel": channel, "status": status, "phone": phone,
                       "travel_band": travel_band, "language": language, "issued": issued_at,
                       "arrived": status == "arrived"}).scalar_one()
    except IntegrityError as exc:
        constraint = getattr(exc.orig.diag, "constraint_name", None)
        if constraint == "tickets_clinic_id_service_day_number_key" and offline_number is not None:
            raise ApiError(409, "Code already taken", f"Another ticket already has code {code_of(conn, clinic_id, offline_number)} today.",
                           type="urn:twen:problem:code-taken") from None
        if constraint == "ticket_counters_last_number_check":  # the cloud stops at 900; 901 to 999 are the board's
            raise ApiError(409, "Full for today", "The clinic has given out all its tickets for today. "
                           "Please come back tomorrow.", type=DAY_FULL) from None
        if constraint != "tickets_one_active_per_phone":
            raise
        if channel != "desk":  # staff aren't signed in, so say nothing about the ticket the number holds
            raise ApiError(409, "Phone already has a ticket", "This number is already in the queue. Dial the USSD "
                           "code and choose Check my ticket.") from None
        # The unique index caught it, whether the other ticket was made long ago or a moment ago by a parallel join.
        held = conn.execute(text("""
            select t.id, c.ticket_prefix || '-' || lpad(t.number::text, 3, '0') as code
            from tickets t join clinics c on c.id = t.clinic_id
            where t.clinic_id = :clinic_id and t.phone = :phone
              and t.status in ('waiting', 'notified', 'arrived', 'called')
        """), {"clinic_id": clinic_id, "phone": phone}).one()
        raise ApiError(409, "Phone already has a ticket", f"This number already holds ticket {held.code}.",
                       ticketId=str(held.id), code=held.code) from None
    append_event(conn, clinic_id, "joined", ticket_id, staff_id, {"channel": channel},
                 actor=None if staff_id else "patient")
    return ticket(conn, clinic_id, ticket_id)


def web_clinic(conn: Connection, ticket_id) -> str:
    """The clinic of today's web ticket. Desk and USSD tickets, and any earlier day's, are not found."""
    clinic_id = conn.execute(text("""
        select clinic_id from tickets
        where id = :id and channel = 'web' and service_day = (now() at time zone 'Africa/Accra')::date
    """), {"id": ticket_id}).scalar()
    if clinic_id is None:
        raise ApiError(404, "Ticket not found")
    return clinic_id


def web_ticket(conn: Connection, ticket_id) -> dict:
    """The patient's view of today's web ticket."""
    clinic_id = web_clinic(conn, ticket_id)
    close_if_stale(conn, clinic_id)  # so yesterday's leftovers don't count in the position
    return public_json(ticket(conn, clinic_id, ticket_id))


def patient_cancel(conn: Connection, clinic_id: str, ticket_id) -> dict:
    """A patient cancels their own ticket (USSD #53, web v0.2.7). The state table lets a patient cancel only a
    waiting or notified ticket; arrived and called are staff's. A repeat on a cancelled ticket returns it as it is.
    Checked under the ticket's lock, so a check-in that lands first can't be cancelled over."""
    lock_clinic(conn, clinic_id)
    t = lock_ticket(conn, clinic_id, ticket_id)
    if t.status not in (*PATIENT_CAN_CANCEL, "cancelled"):
        now = ticket(conn, clinic_id, ticket_id)
        raise ApiError(409, "Invalid transition", f"Ticket {now['code']} is '{t.status}'; ask at the front desk.",
                       type="urn:twen:problem:ticket-conflict", ticket=public_json(now))
    return move(conn, clinic_id, None, ticket_id, "cancel", actor="patient")


def active_ticket(conn: Connection, clinic_id: str, phone: str) -> dict | None:
    """The phone's active ticket at this clinic, from any channel, or None (USSD, #53). There is at most one: the
    unique index tickets_one_active_per_phone. Callers close an earlier day's tickets first (lock_clinic or
    close_if_stale), so a ticket left open from yesterday is never shown as today's."""
    ticket_id = conn.execute(text("""
        select id from tickets
        where clinic_id = :c and phone = :phone and status in ('waiting', 'notified', 'arrived', 'called')
    """), {"c": clinic_id, "phone": phone}).scalar()
    return None if ticket_id is None else ticket(conn, clinic_id, ticket_id)


PUBLIC_FIELDS = ("id", "code", "status", "position", "predictedWait", "holdUntil", "travelBand", "phoneMasked")


def public_json(t: dict) -> dict:
    """Only the contract's PublicTicket fields, picked by name, so a field added to Ticket later stays private."""
    return {name: t[name] for name in PUBLIC_FIELDS}


def code_of(conn: Connection, clinic_id: str, number: int) -> str:
    prefix = conn.execute(text("select ticket_prefix from clinics where id = :c"), {"c": clinic_id}).scalar()
    return f"{prefix}-{number:03d}"


def check_occurred(conn: Connection, clinic_id: str, occurred_at: datetime | None, ticket_row: Row | None = None):
    """The contract's rules for `occurredAt` (v0.2.1). No occurredAt means now, which always passes.

    More than a minute ahead of the server: 422. Before today's service day: 409 day-closed, with the ticket, so a
    replay can't reopen what the midnight close ended. Before the ticket was issued: 422.
    """
    if occurred_at is None:
        return
    row = conn.execute(text("""
        select cast(:at as timestamptz) > now() + :leeway as ahead,
          (cast(:at as timestamptz) at time zone 'Africa/Accra')::date < (now() at time zone 'Africa/Accra')::date
            as old_day
    """), {"at": occurred_at, "leeway": CLOCK_LEEWAY}).one()
    if row.ahead:
        raise ApiError(422, "Validation failed", "occurredAt is more than one minute in the future.")
    if row.old_day:
        extra = {"ticket": ticket(conn, clinic_id, ticket_row.id)} if ticket_row else {}
        raise ApiError(409, "Day has closed", "This happened before today.", type="urn:twen:problem:day-closed",
                       **extra)
    if ticket_row is not None and occurred_at < ticket_row.issued_at:
        raise ApiError(422, "Validation failed", "occurredAt is before the ticket was issued.")


def conflict(conn: Connection, clinic_id: str, ticket_id, detail: str) -> ApiError:
    """A move the state table refuses: 409 ticket-conflict, with the ticket as it is now (v0.2.1)."""
    return ApiError(409, "Invalid transition", detail, type="urn:twen:problem:ticket-conflict",
                    ticket=ticket(conn, clinic_id, ticket_id))


def lock_ticket(conn: Connection, clinic_id: str, ticket_id) -> Row:
    """Lock one ticket until commit. A second tap on the same ticket waits here, then sees the new status."""
    row = conn.execute(text("""
        select id, status, queue_key, issued_at from tickets
        where id = :ticket_id and clinic_id = :clinic_id
        for no key update
    """), {"ticket_id": ticket_id, "clinic_id": clinic_id}).first()
    if row is None:
        raise ApiError(404, "Ticket not found")
    return row


def move(conn: Connection, clinic_id: str, staff_id: str | None, ticket_id, name: str,
         occurred_at: datetime | None = None, actor: str | None = None) -> dict:
    """arrived, seen, no_show, cancel, recall or call, by the state table.

    `occurred_at` (v0.2.1) sets the step time; the event's `at` stays the server's time. It is checked before the
    state, so a tap from yesterday on a ticket the midnight close ended is day-closed, not a conflict.
    `actor` is "patient" for a cancel from the USSD menu (#53), which has no staff id; the caller checks the patient
    may make that move.
    """
    leaves_from, target, event_type = MOVES[name]
    lock_clinic(conn, clinic_id)
    t = lock_ticket(conn, clinic_id, ticket_id)
    check_occurred(conn, clinic_id, occurred_at, t)
    if t.status not in leaves_from:
        if is_repeat(name, t.status):
            return ticket(conn, clinic_id, ticket_id)
        code = ticket(conn, clinic_id, ticket_id)["code"]
        raise conflict(conn, clinic_id, ticket_id, f"Ticket {code} is '{t.status}'; cannot {name.replace('_', '-')}.")

    data = {}
    if name == "recall":
        recall_place(conn, clinic_id, t)
        conn.execute(text("update tickets set status = 'arrived' where id = :id"), {"id": ticket_id})
    else:
        stamp = STAMP.get(target, "closed_at")  # from the fixed map, never from the request
        conn.execute(text(f"update tickets set status = :target, {stamp} = coalesce(cast(:at as timestamptz), now()) "
                          "where id = :id"), {"target": target, "id": ticket_id, "at": occurred_at})
    after = ticket(conn, clinic_id, ticket_id)
    if name == "recall":
        data = {"toPosition": after["position"]}
    append_event(conn, clinic_id, event_type, ticket_id, staff_id, data, actor)
    return after


def call_next(conn: Connection, clinic_id: str, staff_id: str) -> dict | None:
    """Call the first arrived ticket in calling order, or None if nobody has arrived.

    The clinic lock makes a second nurse's tap wait until the first commits, and it then sees the first patient as
    called and takes the next. No `skip locked`: it would also skip a ticket some other write has locked, even a
    repeat tap that changes nothing, and call the second patient before the first.
    """
    lock_clinic(conn, clinic_id)
    called = conn.execute(text("""
        update tickets t
        set status = 'called', called_at = now()
        where t.id = (
          select id from tickets
          where clinic_id = :clinic_id and status = 'arrived'
          order by queue_key, id
          limit 1
          for no key update
        )
        returning t.id
    """), {"clinic_id": clinic_id}).scalar_one_or_none()
    if called is None:
        return None
    append_event(conn, clinic_id, "called", called, staff_id, {})
    return ticket(conn, clinic_id, called)


def line_without(conn: Connection, clinic_id: str, ticket_id) -> list[Row]:
    return conn.execute(text("""
        select id, status, queue_key from tickets
        where clinic_id = :clinic_id and status in ('waiting', 'notified', 'arrived') and id <> :ticket_id
        order by queue_key, id
    """), {"clinic_id": clinic_id, "ticket_id": ticket_id}).all()


def place_between(conn: Connection, ticket_id, before, after) -> None:
    """Give the ticket a sort key between two neighbours, changing no other row.

    Multiply by 0.5 rather than divide by 2: numeric division rounds, so repeated moves into one gap collide.
    The keys go to PostgreSQL as exact numerics, and the maths happens there.
    """
    conn.execute(text("""
        update tickets set queue_key = coalesce(
          (cast(:before as numeric) + cast(:after as numeric)) * 0.5,  -- between two tickets
          cast(:after as numeric) - 1,                                -- ahead of the first
          cast(:before as numeric) + 1,                               -- after the last
          queue_key)                                                  -- alone in the line
        where id = :id
    """), {"before": before, "after": after, "id": ticket_id})


def recall_place(conn: Connection, clinic_id: str, t: Row) -> None:
    """Put a recalled ticket behind every ticket that is arrived now (contract, recallTicket)."""
    others = line_without(conn, clinic_id, t.id)
    arrived = [i for i, o in enumerate(others) if o.status == "arrived"]
    if not arrived:
        return  # nobody else is here: it keeps its key and is called again next
    last = others[arrived[-1]]
    if (t.queue_key, t.id) > (last.queue_key, last.id):
        return  # already behind every arrived ticket
    following = others[arrived[-1] + 1].queue_key if arrived[-1] + 1 < len(others) else None
    place_between(conn, t.id, last.queue_key, following)


def override(conn: Connection, clinic_id: str, staff_id: str, ticket_id, reason: str, to_position: int,
             note: str | None, occurred_at: datetime | None = None) -> dict:
    """Move a ticket in line. `occurred_at` is checked but sets nothing: an override has no step time."""
    lock_clinic(conn, clinic_id)
    t = lock_ticket(conn, clinic_id, ticket_id)
    check_occurred(conn, clinic_id, occurred_at, t)
    if t.status not in IN_LINE:
        code = ticket(conn, clinic_id, ticket_id)["code"]
        raise conflict(conn, clinic_id, ticket_id, f"Ticket {code} is '{t.status}'; only a ticket in line can move.")
    from_position = ticket(conn, clinic_id, ticket_id)["position"]
    others = line_without(conn, clinic_id, ticket_id)
    k = min(to_position, len(others) + 1)
    before = others[k - 2].queue_key if k >= 2 else None
    after = others[k - 1].queue_key if k <= len(others) else None
    place_between(conn, ticket_id, before, after)
    conn.execute(text("update tickets set overridden = true where id = :id"), {"id": ticket_id})
    moved = ticket(conn, clinic_id, ticket_id)
    append_event(conn, clinic_id, "override", ticket_id, staff_id,
                 {"reason": reason, "fromPosition": from_position, "toPosition": moved["position"], "note": note})
    return moved


def update_settings(conn: Connection, clinic_id: str, staff_id: str, changes: dict) -> dict:
    """Set staffOnDuty and/or graceMinutes, and log old and new values in one settings_changed event."""
    columns = {"staffOnDuty": "staff_on_duty", "graceMinutes": "grace_minutes"}
    lock_clinic(conn, clinic_id)
    old = conn.execute(text("select staff_on_duty, grace_minutes from clinics where id = :c"), {"c": clinic_id}).one()
    for field, value in changes.items():
        # The column name comes from the fixed map above, never from the request.
        conn.execute(text(f"update clinics set {columns[field]} = :v where id = :c"), {"v": value, "c": clinic_id})
    data = {field: {"from": getattr(old, columns[field]), "to": value} for field, value in changes.items()}
    append_event(conn, clinic_id, "settings_changed", None, staff_id, data)
    return clinic(conn, clinic_id)


def set_status(conn: Connection, clinic_id: str, staff_id: str, prescriber_in: bool, note: str | None) -> dict:
    """Today's service (#54): overwrite the clinic's one row and log who set what in a status_changed event."""
    lock_clinic(conn, clinic_id)
    row = conn.execute(text("""
        insert into service_status as s (clinic_id, prescriber_in, note) values (:c, :p, :n)
        on conflict (clinic_id) do update set prescriber_in = excluded.prescriber_in, note = excluded.note,
          updated_at = now()
        returning prescriber_in, note, updated_at
    """), {"c": clinic_id, "p": prescriber_in, "n": note}).one()
    append_event(conn, clinic_id, "status_changed", None, staff_id, {"prescriberIn": prescriber_in, "note": note})
    return {"prescriberIn": row.prescriber_in, "note": row.note, "updatedAt": iso(row.updated_at)}


def service_line(conn: Connection, clinic_id: str) -> tuple[bool, str | None] | None:
    """Today's service for the USSD menu and the texts: (prescriber in, note), or None if staff haven't set it today."""
    row = conn.execute(text("""
        select prescriber_in, note from service_status ss
        where clinic_id = :c and (ss.updated_at at time zone 'Africa/Accra')::date = (now() at time zone 'Africa/Accra')::date
    """), {"c": clinic_id}).first()
    return None if row is None else (row.prescriber_in, row.note)


# --- Holding "come now" texts (v0.2.1) ------------------------------------------------------------------

def record_board_poll(conn: Connection, clinic_id: str, pending: int) -> None:
    """The front desk board's events poll carries `pending`: record it as seen. No clinic lock (decision, #76)."""
    conn.execute(text("""
        insert into board_presence as b (clinic_id, last_seen_at, pending) values (:c, now(), :p)
        on conflict (clinic_id) do update set last_seen_at = now(), pending = excluded.pending
    """), {"c": clinic_id, "p": pending})


def texts_on_hold(conn: Connection, clinic_id: str) -> bool:
    """True while new "come now" texts must wait. The SMS worker (#52) asks this before each send.

    Held if the front desk board was seen today and then went quiet for two minutes, or reported `pending` above 0.
    No board seen today means never held. A change is recorded once: `textsHeldSince` and a texts_held event, then
    a texts_resumed event when it ends. Only a change takes the clinic lock (to log its event), so polls stay cheap.
    """
    row = conn.execute(text("""
        select texts_held_since is not null as held,
          (last_seen_at at time zone 'Africa/Accra')::date = (now() at time zone 'Africa/Accra')::date
            and (last_seen_at < now() - :quiet or pending > 0) as should_hold,
          pending
        from board_presence where clinic_id = :c
    """), {"c": clinic_id, "quiet": QUIET_FOR}).first()
    if row is None or row.held == row.should_hold:
        return bool(row and row.held)
    lock_clinic(conn, clinic_id)  # clinic first, then the presence row, like every write
    if row.should_hold:
        changed = conn.execute(text("""
            update board_presence set texts_held_since = now() where clinic_id = :c and texts_held_since is null
            returning pending
        """), {"c": clinic_id}).first()
        if changed:
            append_event(conn, clinic_id, "texts_held", None, None,
                         {"reason": "pending" if changed.pending > 0 else "quiet", "pending": changed.pending})
    else:
        changed = conn.execute(text("""
            update board_presence b set texts_held_since = null
            from board_presence old where b.clinic_id = :c and old.clinic_id = :c and b.texts_held_since is not null
            returning old.texts_held_since
        """), {"c": clinic_id}).first()
        if changed:
            append_event(conn, clinic_id, "texts_resumed", None, None, {"heldSince": iso(changed.texts_held_since)})
    return row.should_hold
