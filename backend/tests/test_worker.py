"""The "come now" SMS worker (#52). The SMS gateway is replaced by a fake, so no text is sent and no key is needed."""

import pytest
from sqlalchemy import text

from app import sms, worker
from app.db import engine
from tests.test_web import fresh_limits, join  # noqa: F401 - fresh_limits resets the join rate limits per test

PHONE = "+233244000111"


@pytest.fixture
def sent(monkeypatch):
    """Every text the worker sends, as (phone, body). Set `sent.fail` to make the gateway refuse."""
    class Sent(list):
        fail = False

    out = Sent()

    def fake_send(phone, message):
        if out.fail:
            raise sms.SmsError("gateway HTTP 403: SMS not switched on")
        out.append((phone, message))
        return f"job-{len(out)}"

    monkeypatch.setattr(sms, "send", fake_send)
    return out


def outbox():
    with engine.connect() as conn:
        return conn.execute(text("select status, attempts, next_attempt_at, last_error from sms_outbox")).all()


def test_the_first_in_line_gets_one_come_now_text(board, sent):
    ticket = join(board, PHONE, "30_60").json()
    worker.tick()
    worker.tick()  # a second round sends nothing more
    assert len(sent) == 1
    phone, body = sent[0]
    assert phone == PHONE and "B-001" in body and len(body) <= 160
    assert "delete it after 30 days" in body  # the purpose notice (SEC12) reaches USSD and desk patients too
    t = board.queue()[0]
    assert (t["status"], t["smsStatus"]) == ("notified", "sent")
    assert t["notifiedAt"] and t["smsUpdatedAt"] and t["holdUntil"]
    types = [e["type"] for e in board.events() if e["ticketId"] == ticket["id"]]
    assert types == ["joined", "notified", "sms_updated"]


def test_next_in_line_is_texted_even_when_the_range_starts_past_their_travel_time(board, sent, monkeypatch):
    # The learned model's range for the first in line started at 23 minutes on the VM (17 Dec), so on the wait alone
    # an "under 15" patient was never texted.
    from app import predictor
    monkeypatch.setattr(predictor, "predict_many", lambda snaps: [predictor.WaitRange(23, 102, "gbm") for _ in snaps])
    join(board, PHONE, "under_15")
    join(board, "+233244000222", "under_15")  # second in line with one nurse on duty: not yet
    worker.tick()
    assert [p for p, _ in sent] == [PHONE]


def test_a_ticket_far_back_is_not_texted_yet(board, sent):
    for _ in range(8):
        board.desk()  # eight patients already at the clinic, ahead in line
    join(board, PHONE, "under_15")
    worker.tick()
    assert sent == [] and outbox() == []
    assert board.queue()[-1]["status"] == "waiting"


def test_no_text_while_the_board_still_has_taps_to_send(board, sent):
    board.get(f"/clinics/{board.clinic}/events", pending=2)  # the front desk board is back, outbox not empty
    join(board, PHONE, "30_60")
    worker.tick()
    assert sent == []
    board.get(f"/clinics/{board.clinic}/events", pending=0)
    worker.tick()
    assert len(sent) == 1


def test_a_refused_text_is_retried_later(board, sent):
    sent.fail = True
    join(board, PHONE, "30_60")
    worker.tick()
    [(status, attempts, next_at, error)] = outbox()
    assert (status, attempts) == ("queued", 1) and next_at is not None and "403" in error
    assert board.queue()[0]["smsStatus"] == "queued"


def test_a_patient_who_arrives_first_gets_no_text(board, sent):
    ticket = join(board, PHONE, "30_60").json()
    with engine.begin() as conn:
        worker.queue_due(conn, board.clinic)  # queued, not yet sent
    board.post(f"/tickets/{ticket['id']}/arrived", {})
    worker.tick()
    assert sent == []
    [(status, _, next_at, error)] = outbox()
    assert (status, next_at) == ("failed", None) and "moved on" in error


def test_two_workers_never_claim_the_same_text(board, sent):
    join(board, PHONE, "30_60")
    with engine.begin() as conn:
        worker.queue_due(conn, board.clinic)
    assert worker.claim() is not None
    assert worker.claim() is None  # the first claim pushed it ahead


@pytest.mark.parametrize("clinic", ["Demo District Hospital OPD", "X" * 30])
def test_the_text_says_why_we_keep_the_number_and_fits_one_sms(clinic):
    """SEC12: the only text a patient gets says what the number is for and when it goes, in one 160-character SMS
    for a clinic name up to 30 characters. Plain GSM characters, so the gateway doesn't switch to 70-character parts."""
    body = worker.body("B-047", clinic)
    assert "only for this visit" in body and "30 days" in body
    assert len(body) <= 160
    assert body.isascii()
