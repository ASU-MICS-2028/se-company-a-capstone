"""The class's shared USSD code (#120): POST /ussd/shared, signed JSON from the shared gateway.

The menu itself is tested in test_ussd.py. These tests cover what this route adds: the signature, the JSON shape,
and simulator sessions that must save nothing. Phone numbers are made up, as everywhere in the tests.
"""

import hashlib
import hmac
import json
import time

import pytest
from sqlalchemy import text

from app import ussd_api
from app.db import engine

SECRET = "test-shared-ussd-secret"
PHONE = "233244000111"  # the gateway sends international format without the +


@pytest.fixture(autouse=True)
def shared_secret(monkeypatch):
    monkeypatch.setenv(ussd_api.SHARED_SECRET_ENV, SECRET)
    monkeypatch.delenv("TWEN_USSD_CLINIC_ID", raising=False)


def post(board, path=(), session="nalo:abc", phone=PHONE, simulated=False, secret=SECRET, age=0, signature=None):
    body = json.dumps({"session_id": session, "phone": phone, "network": "MTN", "input": path[-1] if path else "",
                       "path": list(path), "simulated": simulated}).encode()
    timestamp = str(int(time.time()) - age)
    sig = signature or hmac.new(secret.encode(), timestamp.encode() + b"." + body, hashlib.sha256).hexdigest()
    return board.client.post("/ussd/shared", content=body, headers={
        "Content-Type": "application/json", "X-USSD-Timestamp": timestamp, "X-USSD-Signature": sig})


def screen(board, path=(), **kwargs) -> dict:
    response = post(board, path, **kwargs)
    assert response.status_code == 200
    return response.json()


def tickets():
    with engine.begin() as conn:
        return conn.execute(text("select phone, channel, travel_band from tickets")).all()


def test_the_first_screen_is_the_same_menu_without_the_prefix(board):
    assert screen(board) == {"message": "Twen: demo-opd\n1. Join the queue\n2. Check my ticket", "end": False}


def test_a_real_phone_joins_in_three_screens_and_gets_a_ticket(board):
    assert screen(board, ["1"])["message"].startswith("How long does it take you to get here")
    done = screen(board, ["1", "3"])
    assert done["end"] is True and done["message"].startswith("Ticket B-001.")
    assert tickets() == [("+233244000111", "ussd", "30_60")]


def test_a_repeated_step_never_makes_a_second_ticket(board):
    first = screen(board, ["1", "2"])
    assert screen(board, ["1", "2"]) == first
    assert len(tickets()) == 1


def test_a_wrong_choice_shows_the_menu_again_with_a_note(board):
    answer = screen(board, ["7"])
    assert answer["end"] is False and answer["message"].startswith("Please reply 1 or 2.")


def test_check_and_cancel_from_a_real_phone(board):
    screen(board, ["1", "1"], session="nalo:one")
    check = screen(board, ["2"], session="nalo:two")
    assert check["end"] is False and check["message"].endswith("1. Cancel my ticket")
    assert screen(board, ["2", "1"], session="nalo:two")["message"] == (
        "Ticket B-001 is cancelled. Dial again and choose 1 if you need to join.")


@pytest.mark.parametrize("path", [["1", "3"], ["2", "1"]])
def test_a_simulator_session_saves_nothing(board, path):
    answer = screen(board, path, simulated=True)
    assert answer == {"message": ussd_api.SIMULATED[4:], "end": True}
    assert tickets() == []


def test_a_simulator_session_finds_no_ticket_even_for_a_real_number(board):
    screen(board, ["1", "1"], session="nalo:real")
    assert screen(board, ["2"], session="sim:1", simulated=True)["message"] == ussd_api.NO_TICKET[4:]


def test_a_simulator_session_still_sees_the_menus(board):
    assert screen(board, [], simulated=True)["message"].startswith("Twen: demo-opd")
    assert screen(board, ["1"], simulated=True)["message"].startswith("How long")


@pytest.mark.parametrize("kwargs", [
    {"secret": "someone-elses-secret"},
    {"signature": "0" * 64},
    {"age": 301},
    {"age": -301},
])
def test_an_unsigned_or_old_request_gets_401_and_saves_nothing(board, kwargs):
    assert post(board, ["1", "3"], **kwargs).status_code == 401
    assert tickets() == []


def test_with_no_secret_configured_every_request_is_refused(board, monkeypatch):
    monkeypatch.delenv(ussd_api.SHARED_SECRET_ENV)
    assert post(board).status_code == 401


def test_a_body_that_isnt_a_session_gets_the_apology_not_an_error(board):
    timestamp = str(int(time.time()))
    body = b"not json"
    sig = hmac.new(SECRET.encode(), timestamp.encode() + b"." + body, hashlib.sha256).hexdigest()
    response = board.client.post("/ussd/shared", content=body,
                                 headers={"X-USSD-Timestamp": timestamp, "X-USSD-Signature": sig})
    assert response.status_code == 200
    assert response.json() == {"message": ussd_api.SORRY[4:], "end": True}


def test_a_bad_phone_from_a_real_session_gets_the_apology(board):
    assert screen(board, ["1", "3"], phone="not-a-number")["message"] == ussd_api.SORRY[4:]
    assert tickets() == []


def test_a_phone_sent_as_a_number_is_not_written_to_the_log(board, caplog):
    digits = int(PHONE.strip("+"))
    assert screen(board, phone=digits)["message"] == ussd_api.SORRY[4:]
    assert "ValidationError" in caplog.text  # the failure itself is still logged
    assert str(digits) not in caplog.text
