"""Today's service (#54): staff set the prescriber in or away, and the USSD menu and the "come now" text say so."""

from sqlalchemy import text

from app import worker
from app.db import engine
from tests.test_ussd import fits, gateway_secret, screen  # noqa: F401 - gateway_secret sets the USSD secret
from tests.test_web import fresh_limits, join  # noqa: F401 - fresh_limits resets the join rate limits per test
from tests.test_worker import sent  # noqa: F401 - the faked SMS gateway

NOTE = "Nurses are in. Doctor back Monday."


def set_status(board, prescriber_in, note=None, token=None, key=None):
    return board.client.put(f"/clinics/{board.clinic}/status", json={"prescriberIn": prescriber_in, "note": note},
                            headers=board.headers(key, token))


def test_setting_it_fills_the_clinic_and_logs_who_did_it(board):
    assert board.client.get(f"/clinics/{board.clinic}").json()["status"] is None  # not set today
    response = set_status(board, False, f"  {NOTE} ")
    assert response.status_code == 200
    body = response.json()
    assert (body["prescriberIn"], body["note"]) == (False, NOTE) and body["updatedAt"]
    assert board.client.get(f"/clinics/{board.clinic}").json()["status"] == body
    [event] = board.events()
    assert (event["type"], event["ticketId"], event["actor"], event["actorId"]) == ("status_changed", None, "staff",
                                                                                    "staff-ama")
    assert event["data"] == {"prescriberIn": False, "note": NOTE}
    back = set_status(board, True, "   ").json()  # a blank note is no note
    assert (back["prescriberIn"], back["note"]) == (True, None)
    assert len(board.events()) == 2


def test_a_repeat_with_the_same_key_sets_it_once(board):
    first = set_status(board, False, NOTE, key="k1")
    again = set_status(board, False, NOTE, key="k1")
    assert first.json() == again.json() and len(board.events()) == 1


def test_bad_input_and_another_clinic(board):
    for body in ({"prescriberIn": "no"}, {}, {"prescriberIn": False, "note": "x" * 161}):
        response = board.client.put(f"/clinics/{board.clinic}/status", json=body, headers=board.headers())
        assert response.status_code == 422, body
    assert board.client.put("/clinics/other-opd/status", json={"prescriberIn": True},
                            headers=board.headers()).status_code == 404
    assert board.client.put(f"/clinics/{board.clinic}/status", json={"prescriberIn": True}).status_code == 401


def test_yesterdays_status_is_not_todays(board):
    set_status(board, False, NOTE)
    with engine.begin() as conn:
        conn.execute(text("update service_status set updated_at = updated_at - interval '1 day'"))
    assert board.client.get(f"/clinics/{board.clinic}").json()["status"] is None
    assert screen(board, "") == "CON Twen: demo-opd\n1. Join the queue\n2. Check my ticket"


def test_the_ussd_menu_shows_it(board):
    set_status(board, True)
    assert screen(board, "") == "CON Twen: demo-opd\nDoctor in today.\n1. Join the queue\n2. Check my ticket"
    set_status(board, False, "Nurses are in.")
    assert screen(board, "") == ("CON Twen: demo-opd\nDoctor away today. Nurses are in.\n"
                                 "1. Join the queue\n2. Check my ticket")
    assert screen(board, "9").startswith("CON Please reply 1 or 2.\nTwen: demo-opd\nDoctor away today.")


def test_the_menu_fits_with_the_longest_name_and_note(board):
    with engine.begin() as conn:
        conn.execute(text("update clinics set name = :n"), {"n": "Twɛn Ɔdɔ District Hospital [OPD] {East} ~ " * 5})
    set_status(board, False, "Dɔkta wɔ ho? " + "Supercalifragilistic " * 7)  # Twi letters, long words, 160 in all
    for reply in (screen(board, ""), screen(board, "9")):
        fits(reply)
        assert "Doctor away today." in reply and reply.endswith("1. Join the queue\n2. Check my ticket")


def test_the_come_now_text_says_when_the_prescriber_is_away(board, sent):  # noqa: F811 - the fixture imported above
    set_status(board, False, NOTE)
    join(board, "+233244000111", "30_60")
    worker.tick()
    [(_, body)] = sent
    # The away line and the (shorter) purpose notice both always fit; staff's note stays on the USSD menu.
    assert body == ("Twen: come now. Ticket B-001 at demo-opd. Doctor away today. Show this at the desk. "
                    "Number kept for this visit only, deleted in 30 days.")
    assert len(body) <= 160


def test_the_come_now_text_is_plain_when_the_prescriber_is_in(board, sent):  # noqa: F811 - the fixture imported above
    set_status(board, True, NOTE)
    join(board, "+233244000111", "30_60")
    worker.tick()
    [(_, body)] = sent
    assert "Doctor" not in body


def test_the_away_line_survives_the_longest_clinic_name():
    body = worker.body("B-999", "x" * 30, (False, "Nurses are in."))
    assert "Doctor away today." in body and "30 days" in body and len(body) <= 160


def test_every_come_now_text_fits_one_sms():
    for name in ("demo-opd", "Twɛn Ɔdɔ District Hospital OPD"):  # one SMS holds a clinic name up to 30 characters
        for status in (None, (True, None), (False, None), (False, "Dɔkta " + "word " * 40), (False, "x" * 160)):
            fits(worker.body("B-999", name, status))
