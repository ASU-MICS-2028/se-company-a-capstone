"""The patient web page's endpoints (#59): join from the web, then follow the ticket."""

import threading
import time
import uuid

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine, text

from app import limits, main, queue, staff_api, web_api
from app.db import database_url, engine

PHONE = "+233244000111"
OTHER = "+233244000222"
PROBLEM = "application/problem+json"
PUBLIC = {"id", "code", "status", "position", "predictedWait", "holdUntil", "travelBand", "phoneMasked"}


@pytest.fixture(autouse=True)
def fresh_limits():
    for window in (limits.JOINS_PER_ADDRESS, limits.JOINS_PER_ADDRESS_BURST, limits.JOINS_PER_PHONE,
                   limits.READS_PER_ADDRESS):
        window.clear()


def join(board, phone=PHONE, band="30_60", key=None, clinic=None, **extra):
    body = {"phone": phone, "travelBand": band, "language": "tw", **extra}
    headers = {"Idempotency-Key": key} if key else {}
    return board.client.post(f"/clinics/{clinic or board.clinic}/web-tickets", json=body, headers=headers)


def web(board, ticket_id):
    return board.client.get(f"/web-tickets/{ticket_id}")


def test_a_web_join_waits_in_the_same_queue_as_everyone(board):
    board.desk()
    response = join(board)
    assert response.status_code == 201
    ticket = response.json()
    assert set(ticket) == PUBLIC  # nothing else, not even the channel
    assert (ticket["code"], ticket["status"], ticket["position"]) == ("B-002", "waiting", 2)
    assert (ticket["travelBand"], ticket["phoneMasked"]) == ("30_60", "+233 24*****11")
    assert uuid.UUID(ticket["id"]).version == 4
    assert [t["channel"] for t in board.queue()] == ["desk", "web"]
    joined = board.events()[-1]
    assert (joined["type"], joined["actor"], joined["actorId"], joined["data"]) == ("joined", "patient", None,
                                                                                    {"channel": "web"})
    assert PHONE not in str(board.events())


@pytest.mark.parametrize("change", [
    {"phone": "+15555550100"},    # not a Ghana number
    {"phone": "+2330244000111"},  # local 0 kept
    {"phone": "0244000111"},
    {"travelBand": None},
    {"travelBand": "5_10"},
    {"language": "fr"},
    {"name": "Ama"},              # no extra fields
])
def test_bad_input_is_refused(board, change):
    body = {"phone": PHONE, "travelBand": "30_60", "language": "tw", **change}
    response = board.client.post(f"/clinics/{board.clinic}/web-tickets", json=body)
    assert response.status_code == 422
    assert response.headers["content-type"] == PROBLEM


def test_a_phone_with_a_ticket_gets_a_409_that_names_nothing(board):
    desk = board.desk(PHONE).json()
    response = join(board, key="k-409")
    assert response.status_code == 409
    assert set(response.json()) == {"type", "title", "status", "detail"}
    assert desk["code"] not in response.text and desk["id"] not in response.text
    with engine.begin() as conn:  # the copy stored under the key names nothing either
        stored = conn.execute(text("select response_body from idempotency_keys where scope = 'web'")).scalar_one()
    assert set(stored) == {"type", "title", "status", "detail"}


def test_a_lost_reply_retried_with_its_key_returns_the_same_ticket(board):
    first = join(board, key="form-1")
    again = join(board, key="form-1")
    assert (first.status_code, again.status_code) == (201, 201)
    assert again.json() == first.json()
    assert join(board, key="form-2").status_code == 409  # a new submission is a second join
    assert len(board.queue()) == 1


def test_two_joins_for_one_phone_at_once_give_one_ticket(board):
    answers = []
    with engine.connect() as hold:
        hold.execute(text("select from clinics where id = :c for no key update"), {"c": board.clinic})
        threads = [threading.Thread(target=lambda: answers.append(join(board).status_code)) for _ in range(2)]
        for t in threads:
            t.start()
        time.sleep(0.3)  # both wait at the clinic lock
        hold.rollback()
    for t in threads:
        t.join(5)
    assert sorted(answers) == [201, 409]


def test_an_unknown_clinic_is_404_and_leaves_no_key(board):
    assert join(board, clinic="nowhere", key="k-404").status_code == 404
    with engine.begin() as conn:
        assert conn.execute(text("select count(*) from idempotency_keys")).scalar_one() == 0


def test_the_status_page_shows_only_public_fields(board):
    ticket = join(board).json()
    response = web(board, ticket["id"])
    assert response.status_code == 200
    assert response.json() == ticket


def test_only_todays_web_tickets_have_a_page(board):
    desk = board.desk().json()["id"]
    assert web(board, desk).status_code == 404  # desk and USSD tickets have no public page
    assert web(board, uuid.uuid4()).status_code == 404
    assert web(board, "not-a-uuid").status_code == 404
    old = join(board).json()["id"]
    with engine.begin() as conn:
        conn.execute(text("update tickets set issued_at = issued_at - interval '1 day' where id = :id"), {"id": old})
    assert web(board, old).status_code == 404


def test_joins_per_phone_are_limited(board, monkeypatch):
    monkeypatch.setattr(limits, "JOINS_PER_PHONE", limits.Window(1, 3600))
    assert join(board).status_code == 201
    over = join(board)
    assert over.status_code == 429
    assert over.headers["content-type"] == PROBLEM
    assert 0 < int(over.headers["retry-after"]) <= 3600
    assert join(board, OTHER).status_code == 201  # another phone isn't affected


def test_joins_and_reads_per_address_are_limited(board, monkeypatch):
    monkeypatch.setattr(limits, "JOINS_PER_ADDRESS", limits.Window(1, 3600))
    monkeypatch.setattr(limits, "READS_PER_ADDRESS", limits.Window(1, 60))
    ticket = join(board).json()
    assert join(board, OTHER).status_code == 429
    assert web(board, ticket["id"]).status_code == 200
    read_again = web(board, ticket["id"])
    assert read_again.status_code == 429
    assert 0 < int(read_again.headers["retry-after"]) <= 60


def test_a_shared_address_can_take_a_whole_web_day(monkeypatch):
    # Many patients share one address (clinic Wi-Fi, a carrier's NAT), so the hourly limit per address is as high as
    # the clinic's whole web day: the address limit never refuses a real clinic before the daily cap does.
    monkeypatch.delenv("TWEN_WEB_JOINS_PER_ADDRESS_PER_HOUR", raising=False)
    monkeypatch.delenv("TWEN_WEB_TICKETS_PER_DAY", raising=False)
    assert limits.number("TWEN_WEB_JOINS_PER_ADDRESS_PER_HOUR", 300) >= int(queue.WEB_TICKETS_PER_DAY)
    assert limits.JOINS_PER_ADDRESS.limit >= queue.WEB_TICKETS_PER_DAY
    assert limits.JOINS_PER_ADDRESS_BURST.seconds == 60


def test_a_flood_from_one_address_is_stopped_within_the_minute(board, monkeypatch):
    monkeypatch.setattr(limits, "JOINS_PER_ADDRESS_BURST", limits.Window(1, 60))
    assert join(board).status_code == 201
    over = join(board, OTHER)
    assert over.status_code == 429
    assert 0 < int(over.headers["retry-after"]) <= 60


def test_a_retry_of_an_answered_join_does_not_count_against_the_limits(board, monkeypatch):
    # The reply was lost and the page sends the same key again: it gets its ticket back, never a 429.
    monkeypatch.setattr(limits, "JOINS_PER_PHONE", limits.Window(1, 3600))
    monkeypatch.setattr(limits, "JOINS_PER_ADDRESS_BURST", limits.Window(1, 60))
    first = join(board, key="lost-reply")
    again = join(board, key="lost-reply")
    assert (first.status_code, again.status_code) == (201, 201)
    assert again.json() == first.json()
    assert join(board, OTHER, key="new-join").status_code == 429  # a new join still counts
    assert len(board.queue()) == 1


def test_two_copies_of_one_join_at_once_give_one_ticket(board):
    answers = []
    with engine.connect() as hold:
        hold.execute(text("select from clinics where id = :c for no key update"), {"c": board.clinic})
        threads = [threading.Thread(target=lambda: answers.append(join(board, key="double-tap"))) for _ in range(2)]
        for t in threads:
            t.start()
        time.sleep(0.3)  # both wait: one at the clinic lock, the other at the first one's claim of the key
        hold.rollback()
    for t in threads:
        t.join(5)
    assert [a.status_code for a in answers] == [201, 201]
    assert answers[0].json() == answers[1].json()
    assert len(board.queue()) == 1


def test_a_rate_limited_join_leaves_its_key_free(board, monkeypatch):
    monkeypatch.setattr(limits, "JOINS_PER_ADDRESS", limits.Window(1, 3600))
    join(board)
    assert join(board, OTHER, key="after-wait").status_code == 429
    limits.JOINS_PER_ADDRESS.clear()  # the wait is over
    assert join(board, OTHER, key="after-wait").status_code == 201


def test_the_daily_web_cap_sends_patients_to_ussd_or_the_desk(board, monkeypatch):
    monkeypatch.setattr(queue, "WEB_TICKETS_PER_DAY", 1)
    assert join(board).status_code == 201
    full = join(board, OTHER, key="k-full")
    assert full.status_code == 429
    assert 0 < int(full.headers["retry-after"]) <= 86400  # until midnight in Accra
    assert "USSD" in full.json()["detail"]
    assert board.desk("+233244000333").status_code == 201  # the desk still issues tickets
    monkeypatch.setattr(queue, "WEB_TICKETS_PER_DAY", 2)  # the cap passed under this key, so its 429 must not replay
    assert join(board, OTHER, key="k-full").status_code == 201


def test_a_request_answers_503_while_the_database_is_unreachable(board, monkeypatch):
    # Port 1 on this machine is closed, so the connection is refused at once.
    dead = create_engine(database_url("postgresql://postgres:postgres@127.0.0.1:1/twen_test"))
    for module in (staff_api, web_api):
        monkeypatch.setattr(module, "engine", dead)
    for response in (join(board), web(board, uuid.uuid4()), board.client.get(f"/clinics/{board.clinic}")):
        assert response.status_code == 503
        assert response.headers["content-type"].startswith(PROBLEM)
        assert response.json()["status"] == 503
        assert "127.0.0.1" not in response.text  # nothing about the server


def test_a_join_cut_off_mid_way_answers_503_and_its_retry_gets_one_ticket(board, monkeypatch):
    real = queue.issue_ticket

    def cut(conn, *args, **kwargs):
        real(conn, *args, **kwargs)
        conn.execute(text("select pg_terminate_backend(pg_backend_pid())"))  # what a database restart does

    monkeypatch.setattr(queue, "issue_ticket", cut)
    assert join(board, key="k-503").status_code == 503
    monkeypatch.setattr(queue, "issue_ticket", real)
    assert join(board, key="k-503").status_code == 201
    assert len(board.queue()) == 1


def test_a_cancelled_query_is_still_a_500_because_the_database_is_up(board, monkeypatch):
    def slow(conn, *args, **kwargs):
        conn.execute(text("set local statement_timeout = '10ms'"))
        conn.execute(text("select pg_sleep(1)"))

    monkeypatch.setattr(queue, "issue_ticket", slow)
    client = TestClient(main.app, raise_server_exceptions=False)
    response = client.post(f"/clinics/{board.clinic}/web-tickets",
                           json={"phone": PHONE, "travelBand": "30_60", "language": "tw"})
    assert response.status_code == 500


def test_tries_that_meet_a_dead_database_are_given_back(board, monkeypatch):
    # Without this, a patient tapping "join" through a short outage would be locked out for an hour.
    dead = create_engine(database_url("postgresql://postgres:postgres@127.0.0.1:1/twen_test"))
    monkeypatch.setattr(staff_api, "engine", dead)
    for _ in range(limits.JOINS_PER_PHONE.limit + 1):
        assert join(board).status_code == 503
    monkeypatch.setattr(staff_api, "engine", engine)
    assert join(board).status_code == 201


def test_the_clouds_901st_web_ticket_says_full_for_today(board):
    from tests.test_queue import full_for_today
    full_for_today(board)
    response = join(board)
    assert response.status_code == 409 and response.headers["content-type"] == PROBLEM
    assert response.json()["type"] == "urn:twen:problem:day-full"
    assert response.json()["detail"] == "The clinic has given out all its tickets for today. Please come back tomorrow."


def cancel(board, ticket_id, key=None):
    return board.client.post(f"/web-tickets/{ticket_id}/cancel", headers={"Idempotency-Key": key} if key else {})


def test_a_web_patient_cancels_their_own_ticket_once(board):
    mine = join(board).json()
    other = join(board, phone=OTHER).json()
    response = cancel(board, mine["id"], key="k1")
    assert response.status_code == 200
    assert set(response.json()) == PUBLIC
    assert (response.json()["status"], response.json()["position"]) == ("cancelled", None)
    assert web(board, other["id"]).json()["status"] == "waiting"  # only the ticket named in the path
    assert web(board, other["id"]).json()["position"] == 1
    again = cancel(board, mine["id"], key="k1")
    assert (again.status_code, again.json()) == (200, response.json())
    assert cancel(board, mine["id"]).status_code == 200  # a repeat without the key still says cancelled
    cancelled = [e for e in board.events() if e["type"] == "cancelled"]
    assert [(e["ticketId"], e["actor"], e["actorId"]) for e in cancelled] == [(mine["id"], "patient", None)]


def test_a_web_patient_cannot_cancel_once_checked_in(board):
    mine = join(board).json()
    assert board.post(f"/tickets/{mine['id']}/arrived").status_code == 200
    response = cancel(board, mine["id"])
    assert response.status_code == 409
    assert response.headers["content-type"].startswith(PROBLEM)
    assert response.json()["type"] == "urn:twen:problem:ticket-conflict"
    assert set(response.json()["ticket"]) == PUBLIC  # the patient's view, never the staff one
    assert web(board, mine["id"]).json()["status"] == "arrived"


def test_only_a_web_ticket_of_today_can_be_cancelled_from_the_web(board):
    desk = board.desk().json()
    assert cancel(board, desk["id"]).status_code == 404
    assert cancel(board, str(uuid.uuid4())).status_code == 404
    assert board.queue()[0]["status"] == desk["status"]  # untouched
