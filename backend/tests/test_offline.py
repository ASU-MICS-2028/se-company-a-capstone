"""The offline staff board's rules in the backend (#76, contract v0.2.1), one test per rule, then a whole replay.

Times come from this machine's clock, which is the database's clock in the test set-up.
"""

import uuid
from datetime import UTC, datetime, timedelta

import pytest
from sqlalchemy import text

from app.db import engine
from tests.test_queue import PROBLEM, back_a_day


def ago(minutes: float) -> datetime:
    """A moment `minutes` ago. Accra is UTC+0, so the service day is the UTC date.

    A tap meant for today that would land on another day (just after or before midnight) would get 409 day-closed
    for the wrong reason, so the test skips instead of failing. Taps a whole day back are meant for yesterday."""
    now = datetime.now(UTC)
    moment = now - timedelta(minutes=minutes)
    if abs(minutes) < 24 * 60 and moment.date() != now.date():
        pytest.skip("too close to midnight: this backdated tap would fall on another service day")
    return moment


def at(moment: datetime) -> str:
    return moment.isoformat().replace("+00:00", "Z")


def issued_earlier(ticket_id: str, minutes: int = 30) -> None:
    """Make a ticket look issued earlier today, so a tap can be dated before now but after it was issued."""
    with engine.begin() as conn:
        conn.execute(text("update tickets set issued_at = issued_at - make_interval(mins => :m), "
                          "arrived_at = arrived_at - make_interval(mins => :m) where id = :id"),
                     {"m": minutes, "id": ticket_id})


def parse(value: str) -> datetime:
    return datetime.fromisoformat(value)


def last_events(board, n: int) -> list[dict]:
    return board.events(limit=500)[-n:] if n else []


# --- occurredAt -------------------------------------------------------------------------------------------

def test_occurred_at_sets_the_step_times_and_the_event_keeps_the_server_time(board):
    ticket_id = board.desk().json()["id"]
    issued_earlier(ticket_id)
    called, seen = ago(20), ago(8)

    assert board.post(f"/tickets/{ticket_id}/call", {"occurredAt": at(called)}).status_code == 200
    after = board.post(f"/tickets/{ticket_id}/seen", {"occurredAt": at(seen)}).json()

    assert parse(after["calledAt"]) == called
    assert parse(after["closedAt"]) == seen
    for event in last_events(board, 2):
        assert parse(event["at"]) > seen + timedelta(minutes=7)  # when the server learned of it


def test_a_move_without_occurred_at_still_works_and_no_body_equals_an_empty_one(board):
    first, second = board.desk().json()["id"], board.desk().json()["id"]
    assert board.post(f"/tickets/{first}/cancel").status_code == 200
    assert board.post(f"/tickets/{second}/cancel", {}).status_code == 200
    assert board.post(f"/tickets/{second}/cancel", {"occurredAt": None, "extra": 1}).status_code == 422


def test_occurred_at_up_to_a_minute_ahead_is_accepted_and_more_is_422(board):
    ticket_id = board.desk().json()["id"]
    ahead = board.post(f"/tickets/{ticket_id}/call", {"occurredAt": at(ago(-2))})
    assert ahead.status_code == 422
    assert ahead.headers["content-type"] == PROBLEM
    assert board.post(f"/tickets/{ticket_id}/call", {"occurredAt": at(ago(-0.5))}).status_code == 200


def test_occurred_at_before_the_ticket_was_issued_is_422(board):
    ticket_id = board.desk().json()["id"]
    response = board.post(f"/tickets/{ticket_id}/call", {"occurredAt": at(ago(0.2))})
    assert response.status_code == 422
    assert "before the ticket was issued" in response.json()["detail"]


def test_occurred_at_without_a_time_zone_is_422(board):
    ticket_id = board.desk().json()["id"]
    assert board.post(f"/tickets/{ticket_id}/call", {"occurredAt": "2026-12-05T10:00:00"}).status_code == 422


def test_a_tap_from_a_closed_day_is_409_day_closed_with_the_ticket(board):
    ticket_id = board.desk().json()["id"]
    back_a_day(ticket_id)
    yesterday = ago(24 * 60)

    response = board.post(f"/tickets/{ticket_id}/call", {"occurredAt": at(yesterday)})

    body = response.json()
    assert response.status_code == 409
    assert body["type"] == "urn:twen:problem:day-closed"
    assert body["ticket"]["id"] == ticket_id
    assert body["ticket"]["status"] == "cancelled"  # the midnight close, which the replay can't undo


def test_a_walk_in_made_before_today_is_409_day_closed(board):
    response = board.desk(id=str(uuid.uuid4()), code="B-901", occurredAt=at(ago(24 * 60)))
    assert response.status_code == 409
    assert response.json()["type"] == "urn:twen:problem:day-closed"
    assert board.queue() == []


def test_a_stored_key_answers_before_the_occurred_at_check(board):
    """A tap applied at 23:59 and resent at 00:01 gets its first answer, not a 409 for something that did happen."""
    ticket_id = board.desk().json()["id"]
    issued_earlier(ticket_id)
    body = {"occurredAt": at(ago(5))}
    first = board.post(f"/tickets/{ticket_id}/call", body, key="tap-1")
    back_a_day(ticket_id)  # midnight passes before the reply gets through

    again = board.post(f"/tickets/{ticket_id}/call", body, key="tap-1")

    assert (again.status_code, again.json()) == (200, first.json())


# --- Call this ticket -------------------------------------------------------------------------------------

def test_call_calls_the_ticket_the_board_chose_not_the_first_in_line(board):
    first, chosen = board.desk().json()["id"], board.desk().json()["id"]

    response = board.post(f"/tickets/{chosen}/call")

    assert response.json()["status"] == "called"
    assert [(t["id"], t["status"]) for t in board.queue()] == [(first, "arrived"), (chosen, "called")]
    assert last_events(board, 1)[0]["type"] == "called"


def test_call_on_a_called_ticket_is_200_unchanged_and_logs_nothing(board):
    ticket_id = board.desk().json()["id"]
    called = board.post(f"/tickets/{ticket_id}/call").json()
    count = len(board.events(limit=500))
    assert board.post(f"/tickets/{ticket_id}/call").json() == called
    assert len(board.events(limit=500)) == count


def test_call_on_a_ticket_not_here_yet_is_a_conflict(board):
    waiting = board.desk("+233244000111", "15_30", off_site=True).json()["id"]
    response = board.post(f"/tickets/{waiting}/call")
    assert response.status_code == 409
    assert response.json()["type"] == "urn:twen:problem:ticket-conflict"


# --- Conflicts carry the ticket ---------------------------------------------------------------------------

def test_every_refused_move_is_ticket_conflict_with_the_ticket_as_it_is_now(board):
    ticket_id = board.desk().json()["id"]
    board.post(f"/tickets/{ticket_id}/call")
    board.post(f"/tickets/{ticket_id}/seen")

    for path, body in [("no-show", None), ("override", {"reason": "pregnant", "toPosition": 1})]:
        response = board.post(f"/tickets/{ticket_id}/{path}", body)
        problem = response.json()
        assert response.status_code == 409
        assert problem["type"] == "urn:twen:problem:ticket-conflict"
        assert problem["ticket"]["status"] == "seen"
        assert problem["ticket"]["code"] == "B-001"


# --- Walk-ins made offline --------------------------------------------------------------------------------

def test_an_offline_walk_in_keeps_its_id_code_and_time(board):
    walk_in, made = str(uuid.uuid4()), ago(5)
    response = board.desk(id=walk_in, code="B-901", occurredAt=at(made))
    ticket = response.json()
    assert response.status_code == 201
    assert (ticket["id"], ticket["code"], ticket["status"]) == (walk_in, "B-901", "arrived")
    assert parse(ticket["issuedAt"]) == made == parse(ticket["arrivedAt"])


def test_an_offline_walk_in_stands_in_line_by_when_it_was_made(board):
    online = board.desk().json()["id"]  # joined just now, during the outage
    offline = board.desk(id=str(uuid.uuid4()), code="B-901", occurredAt=at(ago(5))).json()["id"]
    assert [t["id"] for t in board.queue()] == [offline, online]


def test_a_replayed_walk_in_answers_200_with_the_same_ticket_even_without_its_key(board):
    walk_in = str(uuid.uuid4())
    first = board.desk(id=walk_in, code="B-901", occurredAt=at(ago(5)))
    again = board.desk(id=walk_in, code="B-901", occurredAt=at(ago(5)))
    assert (again.status_code, again.json()) == (200, first.json())
    assert [e["type"] for e in board.events()] == ["joined"]


def test_an_online_walk_in_keeps_the_boards_id_and_takes_the_clouds_next_number(board):
    """The board sends its own id with every walk-in, online too (#77), and only an offline one brings a code."""
    walk_in = str(uuid.uuid4())
    first = board.desk(id=walk_in)
    again = board.desk(id=walk_in)  # a retry whose reply was lost, without its key
    assert first.status_code == 201
    assert (first.json()["id"], first.json()["code"]) == (walk_in, "B-001")
    assert (again.status_code, again.json()) == (200, first.json())
    assert [e["type"] for e in board.events()] == ["joined"]


def test_an_offline_code_already_used_today_is_409_code_taken(board):
    board.desk(id=str(uuid.uuid4()), code="B-901")
    response = board.desk(id=str(uuid.uuid4()), code="B-901")
    assert response.status_code == 409
    assert response.json()["type"] == "urn:twen:problem:code-taken"
    assert "B-901" in response.json()["detail"]


def test_offline_codes_and_the_cloud_counter_never_meet(board):
    board.desk(id=str(uuid.uuid4()), code="B-901")
    assert board.desk().json()["code"] == "B-001"


def test_bad_offline_walk_ins_are_422(board):
    for extra in [{"code": "B-901"}, {"id": str(uuid.uuid4()), "code": "B-900"},
                  {"id": str(uuid.uuid4()), "code": "B-047"}, {"id": str(uuid.uuid4()), "code": "C-901"},
                  {"id": "not-a-uuid", "code": "B-901"}]:
        assert board.desk(**extra).status_code == 422, extra
    assert board.queue() == []


# --- Holding "come now" texts -----------------------------------------------------------------------------

def clinic(board) -> dict:
    return board.client.get(f"/clinics/{board.clinic}").json()


def hold_events(board) -> list[tuple[str, dict]]:
    return [(e["type"], e["data"]) for e in board.events(limit=500) if e["type"].startswith("texts_")]


def board_went_quiet(minutes: float) -> None:
    with engine.begin() as conn:
        conn.execute(text("update board_presence set last_seen_at = now() - make_interval(secs => :s)"),
                     {"s": minutes * 60})


def test_with_no_front_desk_board_texts_are_never_held(board):
    assert board.events() == []  # a poll without pending: another board
    state = clinic(board)
    assert (state["boardLastSeenAt"], state["textsHeldSince"]) == (None, None)
    assert hold_events(board) == []


def test_pending_above_zero_holds_texts_until_a_poll_reports_zero(board):
    board.events(pending=3)
    held = clinic(board)
    assert held["textsHeldSince"] is not None and held["boardLastSeenAt"] is not None
    board.events(pending=2)  # still sending: one hold, not two

    board.events(pending=0)

    assert clinic(board)["textsHeldSince"] is None
    assert hold_events(board) == [("texts_held", {"reason": "pending", "pending": 3}),
                                  ("texts_resumed", {"heldSince": held["textsHeldSince"]})]


def test_a_quiet_front_desk_board_holds_texts_after_two_minutes(board):
    board.events(pending=0)
    board_went_quiet(1.5)
    assert clinic(board)["textsHeldSince"] is None

    board_went_quiet(2.5)
    assert clinic(board)["textsHeldSince"] is not None  # noticed with no poll from the front desk

    board.events(pending=0)
    assert [kind for kind, _ in hold_events(board)] == ["texts_held", "texts_resumed"]
    assert hold_events(board)[0][1]["reason"] == "quiet"


def test_a_board_last_seen_yesterday_holds_nothing_today(board):
    board.events(pending=4)
    with engine.begin() as conn:
        conn.execute(text("update board_presence set last_seen_at = last_seen_at - interval '1 day'"))
    state = clinic(board)
    assert (state["boardLastSeenAt"], state["textsHeldSince"]) == (None, None)


def test_the_worker_asks_texts_on_hold(board):
    from app import queue

    board.events(pending=1)
    with engine.begin() as conn:
        assert queue.texts_on_hold(conn, board.clinic) is True
    board.events(pending=0)
    with engine.begin() as conn:
        assert queue.texts_on_hold(conn, board.clinic) is False


# --- A whole outage, replayed -----------------------------------------------------------------------------

def test_an_outage_replayed_in_order_and_then_replayed_again(board):
    """The front desk board loses the internet for a while. Meanwhile a second nurse, online, cancels a patient.
    The board then sends its taps in order, each with its key. Then every reply is lost and it sends them all again.
    """
    a, b, c = (board.desk().json()["id"] for _ in range(3))
    for ticket_id in (a, b, c):
        issued_earlier(ticket_id, 40)
    walk_in = str(uuid.uuid4())
    t = [ago(m) for m in (30, 25, 20, 15, 10)]

    board.events(pending=0)
    nurse = board.add_staff("staff-kofi")
    assert board.post(f"/tickets/{c}/cancel", token=nurse).status_code == 200  # online, during the outage

    outbox = [
        ("post", f"/clinics/{board.clinic}/tickets",
         {"id": walk_in, "code": "B-901", "occurredAt": at(t[0]), "phone": None, "travelBand": None,
          "language": "en", "waitOffSite": False}),
        ("post", f"/tickets/{b}/call", {"occurredAt": at(t[1])}),  # the nurse chose B in the room
        ("post", f"/tickets/{b}/seen", {"occurredAt": at(t[2])}),
        ("post", f"/tickets/{c}/arrived", {"occurredAt": at(t[3])}),  # cancelled in the cloud meanwhile
        ("post", f"/tickets/{a}/call", {"occurredAt": at(t[4])}),
    ]
    board.events(pending=len(outbox))
    answers = [board.post(path, body, key=f"tap-{i}") for i, (_, path, body) in enumerate(outbox)]
    events_after = board.events(limit=500)
    board.events(pending=0)

    assert [r.status_code for r in answers] == [201, 200, 200, 409, 200]
    assert answers[3].json()["type"] == "urn:twen:problem:ticket-conflict"
    assert answers[3].json()["ticket"]["status"] == "cancelled"  # shown to staff, not lost
    by_id = {x["id"]: x for x in board.queue(status="arrived,called,seen,cancelled")}
    assert parse(by_id[b]["calledAt"]) == t[1] and parse(by_id[b]["closedAt"]) == t[2]
    assert parse(by_id[a]["calledAt"]) == t[4]
    assert (by_id[walk_in]["code"], by_id[walk_in]["status"]) == ("B-901", "arrived")

    again = [board.post(path, body, key=f"tap-{i}") for i, (_, path, body) in enumerate(outbox)]
    assert [(r.status_code, r.json()) for r in again] == [(r.status_code, r.json()) for r in answers]
    staff_events = [e["type"] for e in board.events(limit=500) if e["type"] not in ("texts_held", "texts_resumed")]
    assert staff_events == [e["type"] for e in events_after if e["type"] not in ("texts_held", "texts_resumed")]
    assert staff_events[-4:] == ["joined", "called", "seen", "called"]  # once each, the conflict logged nothing
    assert [kind for kind, _ in hold_events(board)] == ["texts_held", "texts_resumed"]
