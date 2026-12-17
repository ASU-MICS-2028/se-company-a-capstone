"""Tickets, the queue and the state machine (#50), against the real database.

The state-table test runs every cell of the table in plans/50-tickets-queue-and-the-state-machine.md.
"""

import threading
import traceback
import uuid

import pytest
from sqlalchemy import text
from sqlalchemy.exc import IntegrityError

from app import queue
from app.db import engine

PHONE = "+233244000111"
PROBLEM = "application/problem+json"


def make(board, status):
    """A ticket in the given status, reached the way the board would (notified needs the worker, #52, so SQL)."""
    if status in ("waiting", "notified"):
        ticket_id = board.desk(PHONE, "15_30", off_site=True).json()["id"]
        if status == "notified":
            with engine.begin() as conn:
                conn.execute(text("update tickets set status = 'notified', notified_at = now() where id = :id"),
                             {"id": ticket_id})
        return ticket_id
    ticket_id = board.desk().json()["id"]
    if status == "cancelled":
        board.post(f"/tickets/{ticket_id}/cancel")
    elif status != "arrived":
        assert board.post(f"/clinics/{board.clinic}/queue/call-next").json()["id"] == ticket_id
        if status in ("seen", "no_show"):
            board.post(f"/tickets/{ticket_id}/{status.replace('_', '-')}")
    return ticket_id


STATES = ["waiting", "notified", "arrived", "called", "seen", "no_show", "cancelled"]
# The plan's table: what each move does from each state. "move" changes it, "same" is 200 unchanged.
TABLE = {
    "arrived": ["move", "move", "same", "same", "same", 409, 409],
    "seen": [409, 409, 409, "move", "same", 409, 409],
    "no-show": [409, "move", 409, "move", 409, "same", 409],
    "cancel": ["move", "move", "move", 409, 409, 409, "same"],
    "recall": [409, 409, "same", "move", 409, 409, 409],
    "override": ["move", "move", "move", 409, 409, 409, 409],
}
TARGET = {"arrived": "arrived", "seen": "seen", "no-show": "no_show", "cancel": "cancelled", "recall": "arrived"}
EVENT = {"arrived": "arrived", "seen": "seen", "no-show": "no_show", "cancel": "cancelled", "recall": "recalled",
         "override": "override"}
CELLS = [(m, s, want) for m, row in TABLE.items() for s, want in zip(STATES, row, strict=True)]


@pytest.mark.parametrize(("move", "status", "want"), CELLS, ids=[f"{m}-from-{s}" for m, s, _ in CELLS])
def test_state_table(board, move, status, want):
    ticket_id = make(board, status)
    before = board.get(f"/tickets/{ticket_id}").json()
    events_before = len(board.events(limit=500))
    body = {"reason": "pregnant", "toPosition": 1} if move == "override" else None

    response = board.post(f"/tickets/{ticket_id}/{move}", body)

    events = board.events(limit=500)
    if want == 409:
        assert response.status_code == 409
        assert response.headers["content-type"] == PROBLEM
        assert response.json()["title"] == "Invalid transition"
        assert len(events) == events_before
    elif want == "same":
        assert response.status_code == 200
        assert response.json() == before
        assert len(events) == events_before
    else:
        assert response.status_code == 200
        assert response.json()["status"] == TARGET.get(move, status)
        assert len(events) == events_before + 1
        assert events[-1]["type"] == EVENT[move]
        assert events[-1]["actor"] == "staff"
        assert events[-1]["actorId"] == "staff-ama"


def test_desk_tickets_get_daily_codes_and_start_arrived(board):
    first = board.desk()
    second = board.desk()
    assert first.status_code == 201
    assert [first.json()["code"], second.json()["code"]] == ["B-001", "B-002"]
    assert first.json()["status"] == "arrived"
    assert first.json()["arrivedAt"].endswith("Z")
    assert [first.json()["position"], second.json()["position"]] == [1, 2]
    assert board.events()[0]["type"] == "joined"


def test_a_desk_ticket_can_wait_off_site_with_a_phone_and_a_band(board):
    ticket = board.desk(PHONE, "30_60", off_site=True).json()
    assert ticket["status"] == "waiting"
    assert ticket["phoneMasked"] == "+233 24*****11"
    assert ticket["arrivedAt"] is None


@pytest.mark.parametrize("body", [
    {"phone": None, "travelBand": "30_60", "language": "en", "waitOffSite": True},  # off site needs a phone
    {"phone": PHONE, "travelBand": None, "language": "en", "waitOffSite": True},  # and a band
    {"phone": "0244000111", "language": "en"},  # not E.164
    {"phone": "+2330244000111", "language": "en"},  # the local 0 kept after +233
    {"phone": PHONE, "language": "fr"},
    {"language": "en", "travelBand": "2_hours"},
    {},
])
def test_bad_desk_input_is_422_problem(board, body):
    response = board.post(f"/clinics/{board.clinic}/tickets", body)
    assert response.status_code == 422
    assert response.headers["content-type"] == PROBLEM
    assert board.queue() == []


def test_staff_endpoints_need_a_valid_token(board):
    assert board.client.post(f"/clinics/{board.clinic}/tickets", json={"language": "en"}).status_code == 401
    response = board.desk(token="not-a-real-token")
    assert response.status_code == 401
    assert response.headers["content-type"] == PROBLEM
    assert response.headers["www-authenticate"] == "Bearer"


def test_a_token_for_another_clinic_finds_nothing_here(board):
    ticket_id = board.desk().json()["id"]
    other = board.add_staff("staff-kofi", clinic_id="other-opd")
    assert board.get(f"/tickets/{ticket_id}", token=other).status_code == 404
    assert board.post(f"/tickets/{ticket_id}/cancel", token=other).status_code == 404
    assert board.get(f"/clinics/{board.clinic}/queue", token=other).status_code == 404
    assert board.get(f"/tickets/{ticket_id}").json()["status"] == "arrived"


def test_a_malformed_or_unknown_ticket_id_is_404(board):
    assert board.get("/tickets/not-a-uuid").status_code == 404
    assert board.post(f"/tickets/{uuid.uuid4()}/seen").status_code == 404


def test_one_active_ticket_per_phone(board):
    first = board.desk(PHONE, "15_30", off_site=True).json()
    second = board.desk(PHONE)
    assert second.status_code == 409
    assert second.json()["ticketId"] == first["id"]
    assert second.json()["code"] == first["code"]
    assert len(board.queue()) == 1
    # The refused ticket rolled back its counter step too, so there is no gap in the codes.
    board.post(f"/tickets/{first['id']}/cancel")
    again = board.desk(PHONE)
    assert again.status_code == 201
    assert again.json()["code"] == "B-002"


def test_queue_is_in_calling_order_and_call_next_skips_travellers(board):
    traveller = board.desk(PHONE, "30_60", off_site=True).json()
    here_1 = board.desk().json()
    here_2 = board.desk().json()
    assert [t["id"] for t in board.queue()] == [traveller["id"], here_1["id"], here_2["id"]]

    called = board.post(f"/clinics/{board.clinic}/queue/call-next").json()
    assert called["id"] == here_1["id"]
    assert called["status"] == "called"
    assert called["position"] is None
    assert [(t["id"], t["position"]) for t in board.queue()] == [
        (traveller["id"], 1), (here_1["id"], None), (here_2["id"], 2)]
    assert board.post(f"/clinics/{board.clinic}/queue/call-next").json()["id"] == here_2["id"]
    assert board.post(f"/clinics/{board.clinic}/queue/call-next").status_code == 204  # the traveller isn't here


def test_queue_status_filter_keeps_positions_of_the_whole_line(board):
    board.desk(PHONE, "30_60", off_site=True)
    here = board.desk().json()
    only_arrived = board.queue(status="arrived")
    assert [(t["id"], t["position"]) for t in only_arrived] == [(here["id"], 2)]
    assert board.get(f"/clinics/{board.clinic}/queue", status="arrived,lost").status_code == 422


def test_override_moves_a_ticket_and_records_who_and_why(board):
    tickets = [board.desk().json()["id"] for _ in range(3)]
    moved = board.post(f"/tickets/{tickets[2]}/override", {"reason": "emergency", "toPosition": 1}).json()
    assert moved["position"] == 1
    assert moved["overridden"] is True
    assert [t["id"] for t in board.queue()] == [tickets[2], tickets[0], tickets[1]]
    event = board.events()[-1]
    assert event["actorId"] == "staff-ama"
    assert event["data"] == {"reason": "emergency", "fromPosition": 3, "toPosition": 1, "note": None}
    # Into the middle, and past the end (it goes last).
    board.post(f"/tickets/{tickets[2]}/override", {"reason": "pregnant", "toPosition": 2})
    assert [t["id"] for t in board.queue()] == [tickets[0], tickets[2], tickets[1]]
    board.post(f"/tickets/{tickets[0]}/override", {"reason": "older_person", "toPosition": 99})
    assert [t["id"] for t in board.queue()] == [tickets[2], tickets[1], tickets[0]]


def test_many_overrides_into_one_gap_stay_in_order(board):
    first, last = board.desk().json()["id"], board.desk().json()["id"]
    for _ in range(60):  # more than a float's 52 bits of halving
        moved = board.desk().json()["id"]
        board.post(f"/tickets/{moved}/override", {"reason": "disability", "toPosition": 2})
    order = [t["id"] for t in board.queue()]
    assert order[0] == first and order[-1] == last and len(set(order)) == 62
    assert [t["position"] for t in board.queue()] == list(range(1, 63))


@pytest.mark.parametrize(("body", "status"), [
    ({"reason": "correction", "toPosition": 1}, 422),
    ({"reason": "correction", "toPosition": 1, "note": ""}, 422),
    ({"reason": "correction", "toPosition": 1, "note": "   "}, 422),
    ({"reason": "correction", "toPosition": 1, "note": "issued to the wrong patient"}, 200),
    ({"reason": "other", "toPosition": 1}, 422),
    ({"reason": "pregnant", "toPosition": 0}, 422),
    ({"reason": "pregnant"}, 422),
])
def test_override_reasons(board, body, status):
    ticket_id = board.desk().json()["id"]
    assert board.post(f"/tickets/{ticket_id}/override", body).status_code == status


def test_recall_goes_behind_everyone_who_is_here(board):
    a, b, c = (board.desk().json()["id"] for _ in range(3))
    traveller = board.desk(PHONE, "30_60", off_site=True).json()["id"]
    board.post(f"/clinics/{board.clinic}/queue/call-next")  # calls a
    recalled = board.post(f"/tickets/{a}/recall").json()
    assert recalled["status"] == "arrived"
    assert [t["id"] for t in board.queue()] == [b, c, a, traveller]
    assert board.events()[-1]["data"] == {"toPosition": 3}
    assert board.post(f"/clinics/{board.clinic}/queue/call-next").json()["id"] == b


def test_recall_with_nobody_else_here_is_called_again_next(board):
    a = board.desk().json()["id"]
    board.desk(PHONE, "30_60", off_site=True)
    board.post(f"/clinics/{board.clinic}/queue/call-next")
    board.post(f"/tickets/{a}/recall")
    assert board.post(f"/clinics/{board.clinic}/queue/call-next").json()["id"] == a


def test_a_double_tap_without_a_key_moves_once(board):
    ticket_id = make(board, "called")
    first = board.post(f"/tickets/{ticket_id}/seen")
    second = board.post(f"/tickets/{ticket_id}/seen")
    assert first.status_code == second.status_code == 200
    assert first.json() == second.json()
    assert [e["type"] for e in board.events()].count("seen") == 1


def test_a_repeated_key_returns_the_first_answer(board):
    first = board.desk(key="k-1")
    again = board.desk(key="k-1")
    assert again.status_code == 201
    assert again.json() == first.json()
    assert len(board.queue()) == 1
    # The same key on a different request is refused.
    reused = board.desk(PHONE, key="k-1")
    assert reused.status_code == 422
    assert reused.headers["content-type"] == PROBLEM


def test_call_next_retried_with_its_key_calls_one_patient(board):
    board.desk(), board.desk()
    first = board.post(f"/clinics/{board.clinic}/queue/call-next", key="tap-1")
    retry = board.post(f"/clinics/{board.clinic}/queue/call-next", key="tap-1")
    assert retry.json() == first.json()
    assert [t["status"] for t in board.queue()] == ["called", "arrived"]
    # Nobody left: the 204 is stored and replayed too.
    board.post(f"/clinics/{board.clinic}/queue/call-next", key="tap-2")
    assert board.post(f"/clinics/{board.clinic}/queue/call-next", key="tap-3").status_code == 204
    walk_in = board.desk().json()["id"]  # someone arrives before the retry
    assert board.post(f"/clinics/{board.clinic}/queue/call-next", key="tap-3").status_code == 204
    assert board.get(f"/tickets/{walk_in}").json()["status"] == "arrived"  # the retry called nobody


def test_a_stored_409_replays_as_409(board):
    ticket_id = make(board, "seen")
    assert board.post(f"/tickets/{ticket_id}/no-show", key="late").status_code == 409
    assert board.post(f"/tickets/{ticket_id}/no-show", key="late").status_code == 409


def test_a_stored_409_replays_even_after_the_move_became_possible(board):
    ticket_id = make(board, "arrived")
    assert board.post(f"/tickets/{ticket_id}/seen", key="early").status_code == 409  # not called yet
    board.post(f"/clinics/{board.clinic}/queue/call-next")
    assert board.post(f"/tickets/{ticket_id}/seen", key="early").status_code == 409  # the first answer
    assert board.get(f"/tickets/{ticket_id}").json()["status"] == "called"


def test_a_key_is_scoped_to_its_staff_user(board):
    other = board.add_staff("staff-esi")
    mine = board.desk(key="same-key").json()
    theirs = board.desk(key="same-key", token=other).json()
    assert mine["id"] != theirs["id"]


def test_an_old_key_is_claimed_afresh_after_24_hours(board):
    board.desk(key="old")
    with engine.begin() as conn:
        conn.execute(text("update idempotency_keys set created_at = now() - interval '25 hours'"))
    assert board.desk(PHONE, key="old").status_code == 201
    assert len(board.queue()) == 2


def test_staff_on_duty_and_grace_minutes(board):
    response = board.client.patch(f"/clinics/{board.clinic}", json={"staffOnDuty": 3}, headers=board.headers())
    assert response.status_code == 200
    assert response.json()["staffOnDuty"] == 3
    assert response.json()["graceMinutes"] == 20
    event = board.events()[-1]
    assert (event["type"], event["ticketId"], event["data"]) == ("settings_changed", None,
                                                                {"staffOnDuty": {"from": 1, "to": 3}})
    for bad in [{}, {"staffOnDuty": 51}, {"staffOnDuty": None}, {"graceMinutes": -1}, {"name": "x"}]:
        answer = board.client.patch(f"/clinics/{board.clinic}", json=bad, headers=board.headers())
        assert answer.status_code == 422, bad


def test_the_clinic_is_public_and_counts_its_line(board):
    make(board, "called")  # called: no longer counted
    board.desk(), board.desk()
    clinic = board.client.get(f"/clinics/{board.clinic}").json()
    assert clinic["waitingCount"] == 2
    assert clinic["meanServiceMinutes"] == 17.5  # nobody seen yet today
    assert clinic["status"] is None
    assert board.client.get("/clinics/no-such-clinic").status_code == 404


def test_mean_service_minutes_comes_from_todays_consultations(board):
    ticket_id = make(board, "seen")
    with engine.begin() as conn:
        conn.execute(text("update tickets set called_at = closed_at - interval '12 minutes' where id = :id"),
                     {"id": ticket_id})
    assert board.client.get(f"/clinics/{board.clinic}").json()["meanServiceMinutes"] == 12.0


def test_events_come_in_seq_order_and_after_filters(board):
    for _ in range(5):
        board.desk()
    events = board.events()
    seqs = [e["seq"] for e in events]
    assert seqs == sorted(seqs) == list(range(1, 6))
    assert [e["seq"] for e in board.events(after=3)] == [4, 5]
    assert [e["seq"] for e in board.events(limit=2)] == [4, 5]  # without after: the latest page, oldest first
    assert [e["seq"] for e in board.events(after=1, limit=2)] == [2, 3]
    assert board.get(f"/clinics/{board.clinic}/events", limit=501).status_code == 422


def test_events_cannot_be_changed(board):
    board.desk()
    with pytest.raises(Exception, match="append-only"), engine.begin() as conn:
        conn.execute(text("delete from events"))


def in_parallel(board, hold, then):
    """Run `hold(conn)` in a transaction left open, start `then(conn)` in a second thread, check that the second
    is still waiting after half a second (so the two really overlapped), then commit the first. Returns both results."""
    result = {}

    def second():
        with engine.begin() as conn:
            result["second"] = then(conn)

    with engine.connect() as first:
        tx = first.begin()
        result["first"] = hold(first)
        thread = threading.Thread(target=second)
        thread.start()
        thread.join(0.5)
        assert thread.is_alive(), "the second write should wait for the first one's commit"
        tx.commit()
    thread.join(5)
    return result


def test_two_nurses_calling_next_at_the_same_moment_call_different_patients(board):
    """Nurse A has called the first patient but not committed. Nurse B's tap waits for A's commit at the clinic lock,
    then sees the first patient called and takes the second. A plain read-then-update fails this test: B reads the
    same first patient, waits for A, then calls that patient again."""
    first, second = board.desk().json()["id"], board.desk().json()["id"]
    called = in_parallel(board, lambda c: queue.call_next(c, board.clinic, "staff-ama")["id"],
                         lambda c: queue.call_next(c, board.clinic, "staff-ama")["id"])
    assert (called["first"], called["second"]) == (first, second)
    assert [t["status"] for t in board.queue()] == ["called", "called"]
    assert [e["seq"] for e in board.events()] == [1, 2, 3, 4]


def test_call_next_never_skips_a_patient_another_write_holds(board):
    """Found in review: a repeat tap on patient 1 (it changes nothing) holds patient 1's row. Call-next at that
    moment must still call patient 1, not jump to patient 2. With `skip locked` it called patient 2."""
    first = board.desk().json()["id"]
    board.desk()  # patient 2, who must not be called first
    result = in_parallel(board, lambda c: queue.move(c, board.clinic, "staff-ama", uuid.UUID(first), "arrived"),
                         lambda c: queue.call_next(c, board.clinic, "staff-ama")["id"])
    assert result["first"]["status"] == "arrived"  # the repeat changed nothing
    assert result["second"] == first


def back_a_day(*ticket_ids):
    """Make these tickets (and the day's ticket counter) look as if they were issued yesterday."""
    with engine.begin() as conn:
        conn.execute(text("""
            update tickets set issued_at = issued_at - interval '1 day', queue_key = queue_key - 86400,
              arrived_at = arrived_at - interval '1 day', called_at = called_at - interval '1 day',
              closed_at = closed_at - interval '1 day'
            where id = any(:ids)
        """), {"ids": [uuid.UUID(t) for t in ticket_ids]})
        conn.execute(text("update ticket_counters set service_day = service_day - 1"))  # their numbers were yesterday's


def test_open_tickets_close_at_midnight_and_the_phone_can_join_again(board):
    """Decision #75: every ticket still open from an earlier day is cancelled by the system, reason end_of_day."""
    traveller = board.desk(PHONE, "30_60", off_site=True).json()["id"]
    here = board.desk().json()["id"]
    back_a_day(traveller, here)

    assert board.queue() == []  # the first request after midnight closes them, a read included
    closes = [e for e in board.events() if e["type"] == "cancelled"]
    assert {e["ticketId"] for e in closes} == {traveller, here}
    assert {(e["actor"], e["actorId"], e["data"]["reason"]) for e in closes} == {("system", None, "end_of_day")}
    assert board.get(f"/tickets/{here}").json()["status"] == "cancelled"

    again = board.desk(PHONE)
    assert again.status_code == 201
    assert again.json()["code"] == "B-001"  # a new day's counter
    assert board.post(f"/clinics/{board.clinic}/queue/call-next").json()["id"] == again.json()["id"]


def test_a_write_also_closes_the_old_day_first(board):
    here = board.desk().json()["id"]
    back_a_day(here)
    assert board.post(f"/clinics/{board.clinic}/queue/call-next").status_code == 204  # not yesterday's patient
    assert board.get(f"/tickets/{here}").json()["status"] == "cancelled"
    assert len([e for e in board.events() if e["data"].get("reason") == "end_of_day"]) == 1  # closed once


def test_the_board_lists_only_todays_closed_tickets(board):
    old = make(board, "seen")
    back_a_day(old)
    today = board.desk().json()["id"]
    every_status = ",".join(STATES)
    assert [t["id"] for t in board.queue(status=every_status)] == [today]


def test_an_unexpected_error_answers_500_in_problem_format(board, monkeypatch):
    from fastapi.testclient import TestClient

    from app.main import app

    def broken(*args):
        raise RuntimeError("boom")

    monkeypatch.setattr(queue, "clinic", broken)
    response = TestClient(app, raise_server_exceptions=False).get(f"/clinics/{board.clinic}")
    assert response.status_code == 500
    assert response.headers["content-type"] == PROBLEM
    assert "boom" not in response.text


def test_a_refused_move_after_midnight_still_keeps_the_close(board):
    ticket_id = board.desk().json()["id"]
    board.post(f"/clinics/{board.clinic}/queue/call-next")
    back_a_day(ticket_id)
    assert board.post(f"/tickets/{ticket_id}/no-show", key="late-tap").status_code == 409  # closed first
    with engine.begin() as conn:  # read the rows directly: a request would close the day itself
        status = conn.execute(text("select status from tickets where id = :id"), {"id": ticket_id}).scalar_one()
        closes = conn.execute(text("select count(*) from events where data->>'reason' = 'end_of_day'")).scalar_one()
    assert (status, closes) == ("cancelled", 1)


@pytest.mark.parametrize("value", [True, "1", 1.0])
def test_to_position_must_be_a_json_integer(board, value):
    ticket_id = board.desk().json()["id"]
    response = board.post(f"/tickets/{ticket_id}/override", {"reason": "pregnant", "toPosition": value})
    assert response.status_code == 422


@pytest.mark.parametrize("body", [{"staffOnDuty": True}, {"staffOnDuty": "2"}, {"graceMinutes": 20.0}])
def test_settings_must_be_json_integers(board, body):
    response = board.client.patch(f"/clinics/{board.clinic}", json=body, headers=board.headers())
    assert response.status_code == 422


def test_a_nul_character_is_refused_not_a_500(board):
    ticket_id = board.desk().json()["id"]
    note = board.post(f"/tickets/{ticket_id}/override", {"reason": "correction", "toPosition": 1, "note": "a\u0000b"})
    assert note.status_code == 422
    assert board.get("/clinics/a%00b").status_code == 404


def test_the_same_request_spelled_differently_replays(board):
    first = board.post(f"/clinics/{board.clinic}/tickets", {"language": "en"}, key="k-spell")
    again = board.post(f"/clinics/{board.clinic}/tickets", {"language": "en", "phone": None}, key="k-spell")
    assert (first.status_code, again.status_code) == (201, 201)
    assert again.json()["id"] == first.json()["id"]


def test_framework_errors_are_problems_too(board):
    response = board.post(f"/tickets/{uuid.uuid4()}")  # no such route for POST: 405
    assert response.status_code == 405
    assert response.headers["content-type"] == PROBLEM
    assert "allow" in response.headers


def test_a_database_error_never_logs_the_phone(board, caplog):
    from fastapi.testclient import TestClient

    from app.main import app

    board.desk()
    with engine.begin() as conn:  # a rule the row breaks, so PostgreSQL refuses it and names the constraint
        conn.execute(text("alter table tickets add constraint test_no_phones check (phone is null)"))
    try:
        caplog.set_level("ERROR", logger="app.main")
        response = TestClient(app, raise_server_exceptions=False).post(
            f"/clinics/{board.clinic}/tickets", json={"phone": "+233209998877", "language": "en"},
            headers=board.headers())
    finally:
        with engine.begin() as conn:
            conn.execute(text("alter table tickets drop constraint test_no_phones"))
    assert response.status_code == 500
    assert "test_no_phones" in caplog.text  # the error is logged, with its traceback
    assert "+233209998877" not in caplog.text


def full_for_today(board):
    """Ticket 900 is the cloud's last of the day (v0.2.1); 901 to 999 belong to the board's offline walk-ins."""
    board.desk()
    with engine.begin() as conn:
        conn.execute(text("update ticket_counters set last_number = 900"))


def test_the_clouds_901st_desk_ticket_is_full_for_today(board):
    full_for_today(board)
    response = board.client.post(f"/clinics/{board.clinic}/tickets", json={"phone": None, "language": "en"},
                                 headers=board.headers())
    assert response.status_code == 409
    assert response.json()["type"] == "urn:twen:problem:day-full"
    assert len(board.queue()) == 1  # nothing issued, and the counter stays at 900
    with engine.begin() as conn:
        assert conn.execute(text("select last_number from ticket_counters")).scalar_one() == 900


def test_a_row_the_database_refuses_never_shows_its_phone(board, caplog, monkeypatch):
    """PostgreSQL lists the whole refused row in its message. Nothing that prints the error may show it: not our log,
    and not uvicorn, which prints every unhandled error itself (the error reaches it, as it reaches this client)."""
    def bad_insert(conn, *args):
        conn.execute(text("insert into tickets (clinic_id, number, channel, status, phone, language) "
                          "values ('demo-opd', 500, 'web', 'waiting', :p, 'en')"), {"p": PHONE})

    monkeypatch.setattr("app.queue.create_desk_ticket", bad_insert)
    with pytest.raises(IntegrityError) as caught:
        board.desk()
    printed = "".join(traceback.format_exception(caught.value)) + caplog.text
    assert PHONE not in printed
    assert "23514" in printed and "tickets_check" in printed  # what broke is still named


def test_the_midnight_close_is_stamped_with_the_end_of_the_tickets_own_day(board):
    """Not with the moment someone first opened the app, which would add hours to every time the paper measures."""
    ticket = board.desk().json()["id"]
    back_a_day(ticket)
    back_a_day(ticket)  # left open two days ago
    board.queue()
    with engine.begin() as conn:
        closed, midnight, day = conn.execute(text("""
            select closed_at, (service_day + 1)::timestamp at time zone 'Africa/Accra',
                   (now() at time zone 'Africa/Accra')::date - service_day
            from tickets where id = :id"""), {"id": ticket}).one()
    assert (closed, day) == (midnight, 2)
    event = board.events()[-1]
    assert event["data"]["reason"] == "end_of_day" and event["at"] > queue.iso(closed)  # `at` stays the server's time
