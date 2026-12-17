"""The USSD menu (#53): join, check and cancel from a button phone, through POST /gateway/{secret}/ussd.

Phone numbers here are made up, like everywhere in the tests.
"""

import itertools
import logging
import string
import threading
import time
from datetime import UTC, datetime, timedelta

import pytest
import yaml
from fastapi.testclient import TestClient
from sqlalchemy import create_engine, text
from uvicorn.logging import AccessFormatter

from app import gateway, main, predictor, queue, staff_api, ussd_api
from app.db import database_url, engine
from tests.test_contract import CONTRACT
from tests.test_queue import back_a_day

SECRET = "test-gateway-secret"
PHONE = "+233244000111"
OTHER = "+233244000222"
SORRY = ussd_api.SORRY
NO_TICKET = ussd_api.NO_TICKET
# Characters in both ASCII and the GSM 7-bit basic alphabet, written out here rather than taken from the app,
# so a mistake in the app's own list can't hide.
GSM_ASCII = set(string.ascii_letters + string.digits + " \n.,:;!?'\"()-+*/#%&=<>@$_")
MORNING = datetime(2026, 12, 7, 8, 0, tzinfo=UTC)  # 08:00 in Accra, so no range in these tests runs past midnight


@pytest.fixture(autouse=True)
def naive_waits(monkeypatch):
    """The screens' times below are worked out by hand with the naive rule; the learned model has its own tests."""
    monkeypatch.setattr(predictor, "active", predictor.Naive())


@pytest.fixture(autouse=True)
def gateway_secret(monkeypatch):
    monkeypatch.setenv(gateway.SECRET_ENV, SECRET)
    monkeypatch.delenv("TWEN_USSD_CLINIC_ID", raising=False)


@pytest.fixture
def morning(monkeypatch):
    """Pin the predictor's clock to 08:00. Only the screens and the ranges use it, so the database's clock is free."""
    monkeypatch.setattr(predictor, "now", lambda: MORNING)
    return MORNING


def dial(board, text="", session="s1", phone=PHONE, secret=SECRET, client=None):
    """One step of a session, as Africa's Talking posts it."""
    form = {"sessionId": session, "serviceCode": "*384*1234#", "phoneNumber": phone, "text": text,
            "networkCode": "62001"}
    return (client or board.client).post(f"/gateway/{secret}/ussd", data=form)


def screen(board, text="", **kwargs) -> str:
    response = dial(board, text, **kwargs)
    assert response.status_code == 200
    assert response.headers["content-type"].startswith("text/plain")
    return response.text


def tickets_of(phone):
    with engine.begin() as conn:
        return conn.execute(text("select id, status, channel, travel_band, language from tickets where phone = :p "
                                 "order by issued_at"), {"p": phone}).all()


# --- The menu -------------------------------------------------------------------------------------------

def test_the_first_screen_names_the_clinic_and_offers_two_choices(board):
    assert screen(board, "") == "CON Twen: demo-opd\n1. Join the queue\n2. Check my ticket"


def test_a_whole_join_takes_three_screens_and_uses_the_same_predictor(board, morning):
    assert screen(board, "").startswith("CON Twen")
    assert screen(board, "1") == ("CON How long does it take you to get here, including waiting for transport?\n"
                                  "1. Under 15 min\n2. 15-30 min\n3. 30-60 min\n4. Over 1 hour")
    done = screen(board, "1*3")
    [ticket] = board.queue()
    assert (ticket["channel"], ticket["status"], ticket["travelBand"], ticket["language"]) == ("ussd", "waiting",
                                                                                               "30_60", "en")
    wait = ticket["predictedWait"]  # the staff API's range for the same ticket: the USSD screen shows the same times
    start, end = (datetime.fromisoformat(wait[k]).strftime("%H:%M") for k in ("expectedFrom", "expectedTo"))
    assert done == f"END Ticket B-001. 1st in line. Expected {start}-{end}. Leave home soon. We will SMS you when to leave."
    joined = board.events()[-1]
    assert (joined["type"], joined["actor"], joined["actorId"], joined["data"]) == ("joined", "patient", None,
                                                                                    {"channel": "ussd"})


def test_the_ticket_screen_says_when_to_leave_home(board, morning):
    for _ in range(4):
        board.desk()  # four patients at the desk first, so this one is 5th
    # Naive rule: 5 x 17.5 minutes = 87.5, shown as 65 to 110 minutes from 08:00. Under 15 min of travel: leave 08:50.
    assert screen(board, "1*1") == ("END Ticket B-005. 5th in line. Expected 09:05-09:50. Leave home by 08:50. "
                                    "We will SMS you when to leave.")


def test_wrong_inputs_show_the_screen_again_with_a_note_and_never_count(board):
    assert screen(board, "9").startswith("CON Please reply 1 or 2.\nTwen")
    assert screen(board, "1*9").startswith("CON Please reply 1 to 4.\nHow long")
    assert screen(board, "1*").startswith("CON Please reply 1 to 4.\n")  # an empty reply
    assert screen(board, "1*9*x").startswith("CON Please reply 1 to 4.\n")
    assert tickets_of(PHONE) == []
    # The wrong 9 stays in `text`. The patient then chose 4, so the band is over_60, not 9's neighbour.
    assert screen(board, "1*9*4").startswith("END Ticket B-001.")
    assert [t.travel_band for t in tickets_of(PHONE)] == ["over_60"]


def test_a_missing_text_field_is_the_first_screen(board):
    form = {"sessionId": "s1", "serviceCode": "*384*1234#", "phoneNumber": PHONE}
    response = board.client.post(f"/gateway/{SECRET}/ussd", data=form)
    assert response.text.startswith("CON Twen")


def test_a_plus_sent_unencoded_still_gives_the_right_number(board):
    # In a form body a bare + means a space, so this arrives as " 233244000111".
    body = f"sessionId=s1&serviceCode=*384*1234%23&phoneNumber={PHONE}&text=1*2"
    response = board.client.post(f"/gateway/{SECRET}/ussd", content=body,
                                 headers={"content-type": "application/x-www-form-urlencoded"})
    assert response.text.startswith("END Ticket B-001.")
    assert board.queue()[0]["phoneMasked"] == "+233 24*****11"


@pytest.mark.parametrize("phone", ["", "not-a-number", "0244000111x", "+12"])
def test_a_request_without_a_usable_phone_gets_the_apology(board, phone):
    assert screen(board, "1*3", phone=phone) == SORRY
    assert board.queue() == []


def test_a_request_without_a_session_id_gets_the_apology(board):
    assert screen(board, "1*3", session="") == SORRY
    assert board.queue() == []


# --- Check my ticket and cancel -------------------------------------------------------------------------

def test_check_then_cancel(board, morning):
    screen(board, "1*3", session="s1")
    check = screen(board, "2", session="s2")
    assert check.startswith("CON Ticket B-001. 1st in line. Expected 08:13-08:22.")
    assert check.endswith("We will SMS you when to leave.\n1. Cancel my ticket")
    assert screen(board, "2*7", session="s2").startswith("CON Please reply 1 to cancel.\nTicket B-001.")
    assert screen(board, "2*7*1", session="s2") == ("END Ticket B-001 is cancelled. Dial again and choose 1 if you "
                                                    "need to join.")
    assert [t.status for t in tickets_of(PHONE)] == ["cancelled"]
    cancelled = board.events()[-1]
    assert (cancelled["type"], cancelled["actor"], cancelled["actorId"]) == ("cancelled", "patient", None)
    assert screen(board, "2", session="s3") == NO_TICKET
    assert screen(board, "1*2", session="s4").startswith("END Ticket B-002.")  # the phone can join again


def test_check_finds_a_web_ticket(board):
    board.client.post(f"/clinics/{board.clinic}/web-tickets",
                      json={"phone": PHONE, "travelBand": "15_30", "language": "en"})
    assert screen(board, "2").endswith("\n1. Cancel my ticket")
    assert screen(board, "2*1").startswith("END Ticket B-001 is cancelled.")


def test_a_ticket_at_the_desk_can_be_checked_but_only_staff_cancel_it(board):
    board.desk(PHONE)  # a desk ticket starts as arrived: the state table lets only staff cancel it
    check = screen(board, "2")
    assert check.startswith("END Ticket B-001. 1st in line.")
    assert check.endswith("You are checked in. Please wait nearby.")
    assert "Cancel" not in check
    assert screen(board, "2*1") == check  # even if the patient sends 1 anyway
    assert [t.status for t in tickets_of(PHONE)] == ["arrived"]


def test_a_called_ticket_says_it_is_your_turn(board):
    board.desk(PHONE)
    board.post(f"/clinics/{board.clinic}/queue/call-next")
    assert screen(board, "2") == "END Ticket B-001. It is your turn. Go to the desk now."


def test_a_notified_ticket_says_leave_now_and_can_still_be_cancelled(board):
    screen(board, "1*3")
    with engine.begin() as conn:  # the outbox (#52) will do this; until then, by hand
        conn.execute(text("update tickets set status = 'notified', notified_at = now(), "
                          "hold_until = timestamptz '2026-12-07 09:40Z'"))
    check = screen(board, "2", session="s2")
    assert "Leave home now. We hold your place until 09:40.\n1. Cancel my ticket" in check
    assert screen(board, "2*1", session="s2").startswith("END Ticket B-001 is cancelled.")


def test_joining_with_an_active_ticket_from_any_channel_shows_that_ticket(board, morning):
    board.desk(PHONE, "15_30", off_site=True)
    already = screen(board, "1", session="s1")  # no band question: the phone already holds a ticket
    assert already.startswith("END You already have ticket B-001. 1st in line. Expected 08:13-08:22.")
    assert screen(board, "1*2", session="s2").startswith("END You already have ticket B-001.")
    assert [t.channel for t in tickets_of(PHONE)] == ["desk"]


def test_two_joins_for_one_phone_at_once_give_one_ticket(board):
    answers = []
    with engine.connect() as hold:
        hold.execute(text("select from clinics where id = :c for no key update"), {"c": board.clinic})
        threads = [threading.Thread(target=lambda s=s: answers.append(dial(board, "1*3", session=s).text))
                   for s in ("s1", "s2")]
        for t in threads:
            t.start()
        time.sleep(0.3)  # both wait at the clinic lock
        hold.rollback()
    for t in threads:
        t.join(5)
    assert len(tickets_of(PHONE)) == 1
    assert sorted(a.split(" B-")[0] for a in answers) == ["END Ticket", "END You already have ticket"]


def test_a_cancel_while_the_board_is_offline_wins_over_its_replay(board):
    """Demo step 5: the board is offline, the patient cancels by USSD. When the board replays its taps, a move on
    that ticket is refused with the ticket as it is now (offline replay rules), so staff see it was cancelled."""
    screen(board, "1*3")
    [ticket] = board.queue()
    assert screen(board, "2*1", session="s2").startswith("END Ticket B-001 is cancelled.")
    replay = board.post(f"/tickets/{ticket['id']}/arrived", key="offline-tap-1")
    assert replay.status_code == 409
    assert replay.json()["type"] == "urn:twen:problem:ticket-conflict"
    assert replay.json()["ticket"]["status"] == "cancelled"
    assert board.post(f"/tickets/{ticket['id']}/cancel").status_code == 200  # a staff cancel replayed: no change


def test_yesterdays_open_ticket_is_closed_before_the_phone_is_looked_up(board):
    screen(board, "1*3")
    back_a_day(board.queue()[0]["id"])
    assert screen(board, "2", session="s2") == NO_TICKET
    assert screen(board, "1*3", session="s3").startswith("END Ticket B-001.")  # today's counter starts again


# --- Safe to repeat (NFR08) ------------------------------------------------------------------------------

def test_a_repeated_step_gets_the_first_screen(board):
    first = screen(board, "1*3")
    assert screen(board, "1*3") == first
    assert len(tickets_of(PHONE)) == 1


def test_a_late_retry_of_a_join_never_issues_a_second_ticket(board):
    """The phone rule alone can't catch this one: by the time the retry comes, the first ticket is closed."""
    first = screen(board, "1*3", session="s1")
    board.post(f"/tickets/{board.queue()[0]['id']}/cancel")  # staff cancel it
    assert screen(board, "1*3", session="s1") == first  # the same step of the same session, sent again
    assert [t.status for t in tickets_of(PHONE)] == ["cancelled"]


def test_a_late_retry_of_a_cancel_never_cancels_the_next_ticket(board):
    screen(board, "1*3", session="s1")
    cancelled = screen(board, "2*1", session="s2")
    assert screen(board, "1*2", session="s3").startswith("END Ticket B-002.")  # the patient joins again
    assert screen(board, "2*1", session="s2") == cancelled  # session s2's cancel, sent again late
    assert [t.status for t in tickets_of(PHONE)] == ["cancelled", "waiting"]


def test_the_same_step_twice_at_once_issues_one_ticket(board):
    answers = []
    with engine.connect() as hold:
        hold.execute(text("select from clinics where id = :c for no key update"), {"c": board.clinic})
        threads = [threading.Thread(target=lambda: answers.append(dial(board, "1*3").text)) for _ in range(2)]
        for t in threads:
            t.start()
        time.sleep(0.3)
        hold.rollback()
    for t in threads:
        t.join(5)
    assert len(tickets_of(PHONE)) == 1
    assert answers[0] == answers[1]


def test_a_session_id_sent_again_with_another_phone_gets_the_apology_not_the_first_ticket(board):
    first = screen(board, "1*3", phone=PHONE)
    assert screen(board, "1*3", phone=OTHER) == SORRY
    assert "B-001" in first
    assert tickets_of(OTHER) == []


def test_a_step_that_failed_can_be_sent_again(board, monkeypatch):
    real = queue.issue_ticket

    def broken(*args, **kwargs):
        raise RuntimeError("the disk is full")

    monkeypatch.setattr(queue, "issue_ticket", broken)
    assert screen(board, "1*3") == SORRY
    monkeypatch.setattr(queue, "issue_ticket", real)
    assert screen(board, "1*3").startswith("END Ticket B-001.")  # the failure stored nothing under the key


# --- The secret and the logs -----------------------------------------------------------------------------

@pytest.mark.parametrize("secret", ["wrong", SECRET + "x", SECRET[:-1], "tɛst"])
def test_a_wrong_secret_is_403_and_does_nothing(board, secret):
    response = dial(board, "1*3", secret=secret)
    assert response.status_code == 403
    assert board.queue() == []


def test_with_no_secret_configured_every_call_is_refused(board, monkeypatch):
    monkeypatch.delenv(gateway.SECRET_ENV)
    assert dial(board, "", secret=SECRET).status_code == 403
    monkeypatch.setenv(gateway.SECRET_ENV, "")
    assert dial(board, "", secret="x").status_code == 403


@pytest.mark.parametrize("path", [f"/gateway/{SECRET}/ussd", f"/gateway/{SECRET}/sms-delivery",
                                  f"/gateway/{SECRET}/ussd?x=1", f"/gateway/{SECRET}"])
def test_the_access_log_shows_the_route_template_never_the_secret(caplog, path):
    caplog.set_level(logging.INFO, logger="uvicorn.access")
    # Exactly how uvicorn 0.54 logs a request (protocols/http/h11_impl.py).
    logging.getLogger("uvicorn.access").info('%s - "%s %s HTTP/%s" %d', "127.0.0.1:50000", "POST", path, "1.1", 200)
    record = caplog.records[-1]
    line = AccessFormatter('%(client_addr)s - "%(request_line)s" %(status_code)s', use_colors=False).format(record)
    assert SECRET not in line and SECRET not in caplog.text
    assert "/gateway/{secret}" in line


def test_other_access_log_lines_are_left_alone(caplog):
    caplog.set_level(logging.INFO, logger="uvicorn.access")
    logging.getLogger("uvicorn.access").info('%s - "%s %s HTTP/%s" %d', "127.0.0.1:50000", "GET", "/health", "1.1", 200)
    assert '"GET /health HTTP/1.1" 200' in caplog.text


def test_no_full_phone_number_reaches_a_log_an_event_or_a_stored_answer(board, caplog, monkeypatch):
    caplog.set_level(logging.DEBUG)
    screen(board, "")
    screen(board, "1*3")
    screen(board, "2", session="s2")
    screen(board, "2*1", session="s2")
    screen(board, "1*3", session="s3", phone=OTHER)

    def broken(*args):
        raise RuntimeError("boom")

    monkeypatch.setattr(queue, "active_ticket", broken)
    assert screen(board, "2", session="s4") == SORRY  # a failure is logged, with its traceback
    assert "could not answer" in caplog.text
    for phone in (PHONE, OTHER):
        assert phone not in caplog.text and phone[1:] not in caplog.text
    with engine.begin() as conn:
        stored = conn.execute(text("select coalesce(string_agg(response_body::text, ' '), '') from idempotency_keys"))
        events = conn.execute(text("select coalesce(string_agg(data::text || coalesce(actor_id, ''), ' '), '') "
                                   "from events"))
        for blob in (stored.scalar_one(), events.scalar_one()):
            assert PHONE[1:] not in blob and OTHER[1:] not in blob


# --- Failures always get a screen ------------------------------------------------------------------------

def test_while_the_database_is_down_every_step_answers_200_with_the_apology(board, monkeypatch, caplog):
    dead = create_engine(database_url("postgresql://postgres:postgres@127.0.0.1:1/twen_test"))
    for module in (staff_api, ussd_api):
        monkeypatch.setattr(module, "engine", dead)
    for step in ("", "1", "1*3", "2", "2*1"):
        assert screen(board, step) == SORRY
    assert "OperationalError" in caplog.text
    assert PHONE not in caplog.text


def test_a_wrong_clinic_id_in_config_gets_the_apology(board, monkeypatch):
    monkeypatch.setenv("TWEN_USSD_CLINIC_ID", "nowhere")
    for step in ("", "1", "1*3", "2", "2*1"):
        assert screen(board, step) == SORRY


def test_an_unexpected_error_is_still_a_screen_not_a_500(board, monkeypatch):
    monkeypatch.setattr(ussd_api, "walk", lambda text: 1 / 0)
    client = TestClient(main.app, raise_server_exceptions=False)
    response = dial(board, "1", client=client)
    assert (response.status_code, response.text) == (200, SORRY)


# --- Every screen fits ------------------------------------------------------------------------------------

def fits(reply: str) -> None:
    assert len(reply) <= 160, (len(reply), reply)
    assert set(reply) <= GSM_ASCII, set(reply) - GSM_ASCII
    assert ussd_api.checked(reply) == reply  # the runtime guard leaves a good screen alone


def worst_tickets():
    """Every kind of ticket a screen can show, with the longest values: code B-999, 999th in line, two clock times
    with four digits each, a hold time, and each way the time and the leave-home line can read."""
    now = MORNING
    waits = [
        None,  # no staff on duty
        (now + timedelta(minutes=40), now + timedelta(minutes=600)),  # today; leave home by a time
        (now + timedelta(minutes=5), now + timedelta(minutes=900)),  # today; leave home soon
        (now + timedelta(minutes=900), now + timedelta(minutes=2000)),  # past midnight: "Expected after"
        (now + timedelta(days=2), now + timedelta(days=3)),  # "You may not be seen today"
    ]
    for status, wait, band, hold in itertools.product(("waiting", "notified", "arrived", "called"), waits,
                                                      (None, "under_15", "over_60"), (None, "2026-12-07T23:59:00Z")):
        yield {"code": "B-999", "status": status, "position": None if status == "called" else 999,
               "travelBand": band, "holdUntil": hold,
               "predictedWait": None if wait is None else {"expectedFrom": queue.iso(wait[0]),
                                                           "expectedTo": queue.iso(wait[1])}}


def test_every_ticket_screen_fits_in_160_gsm_characters(morning):
    longest = 0
    for t in worst_tickets():
        for reply in ("END " + ussd_api.about(t), "END " + ussd_api.about(t, "You already have ticket"),
                      ussd_api.check_screen(t, wrong=False), ussd_api.check_screen(t, wrong=True)):
            fits(reply)
            longest = max(longest, len(reply))
    assert longest > 120  # the worst cases really are long, so the check means something


def test_every_other_screen_fits_in_160_gsm_characters(board):
    with engine.begin() as conn:  # the longest clinic name, with Twi letters and characters GSM doesn't have
        conn.execute(text("update clinics set name = :n"), {"n": "Twɛn Ɔdɔ District Hospital [OPD] {East} ~ " * 5})
    menu = screen(board, "")
    assert menu.startswith("CON Twen: Twen Odo District Hospital OPD")
    for reply in (menu, screen(board, "9"), screen(board, "1"), screen(board, "1*9"), NO_TICKET, SORRY,
                  "END Ticket B-999 is cancelled. Dial again and choose 1 if you need to join."):
        fits(reply)


def test_the_contracts_examples_are_what_the_menu_shows(monkeypatch):
    """The contract's example replies, rendered by the code, so the two can't drift apart."""
    operation = yaml.safe_load(CONTRACT.read_text(encoding="utf-8"))["paths"]["/gateway/{secret}/ussd"]["post"]
    examples = {name: e["value"] for name, e in operation["responses"]["200"]["content"]["text/plain"]["examples"].items()}
    monkeypatch.setattr(predictor, "now", lambda: datetime(2026, 11, 30, 9, 0, tzinfo=UTC))
    ticket = {"code": "B-047", "status": "waiting", "position": 26, "travelBand": "30_60", "holdUntil": None,
              "predictedWait": {"expectedFrom": "2026-11-30T10:30:00Z", "expectedTo": "2026-11-30T11:00:00Z"}}
    assert examples == {
        "menu": f"CON Twen: {ussd_api.plain('Demo District Hospital OPD')}\n{ussd_api.MENU}",
        "done": "END " + ussd_api.about(ticket),
        "check": ussd_api.check_screen(ticket, wrong=False),
        "full": ussd_api.FULL,
        "failed": SORRY,
    }
    for reply in examples.values():
        fits(reply)


def test_the_runtime_guard_cuts_a_screen_that_breaks_the_rules(caplog):
    assert ussd_api.checked("END " + "x" * 200) == "END " + "x" * 156
    assert ussd_api.checked("END Twɛn") == "END Tw?n"
    assert "broke the length or character rule" in caplog.text


def test_ordinals():
    assert [ussd_api.ordinal(n) for n in (1, 2, 3, 4, 11, 12, 13, 21, 22, 23, 101, 111, 112, 999)] == [
        "1st", "2nd", "3rd", "4th", "11th", "12th", "13th", "21st", "22nd", "23rd", "101st", "111th", "112th", "999th"]


def test_the_clouds_901st_ussd_join_says_full_for_today(board):
    from tests.test_queue import full_for_today
    full_for_today(board)
    assert screen(board, "1*1") == "END Sorry, the clinic is full for today. Please come back tomorrow."
    assert tickets_of(PHONE) == []
