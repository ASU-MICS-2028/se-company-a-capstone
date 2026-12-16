"""The predictor port (#51): the adapters' maths, the fallback, the speed budget, and the waits on tickets."""

import itertools
import math
import random
import time
from datetime import UTC, datetime, timedelta

import pytest
from sqlalchemy import text

from app import predictor
from app.db import engine
from app.predictor import (
    MMc,
    Naive,
    QueueSnapshot,
    WaitRange,
    erlang_b,
    erlang_quantile,
)

AT = datetime(2026, 12, 1, 9, 30, tzinfo=UTC)


def snap(position=1, staff=3, mean=5.0, arrivals=30.0, arrived_ahead=0):
    return QueueSnapshot(position, arrived_ahead, staff, mean, 0.0, arrivals, AT)


# --- The adapters' maths ---------------------------------------------------------------------------------

def test_naive_matches_the_interface_doc():
    assert Naive().predict(snap(position=26, staff=3, mean=5.0)) == WaitRange(32, 55, "naive")  # 26 x 5 / 3 = 43.3


def test_mmc_overloaded_matches_josephs_review_of_72():
    # 5 doctors, 10-minute consultations, 100 arrivals an hour, 9 ahead: wait for 10 consultations at 0.5 a minute
    assert MMc().predict(snap(position=10, staff=5, mean=10.0, arrivals=100.0)) == WaitRange(15, 24, "mmc")
    # Henry's first rule (9 - 5 + 1 = 5 consultations) gave 6 to 13: the c-patient undercount Joseph found
    assert (math.floor(erlang_quantile(5, 0.5, 0.25)), math.ceil(erlang_quantile(5, 0.5, 0.75))) == (6, 13)


def test_mmc_counts_the_queue_even_in_a_quiet_hour():
    # Joseph's second finding: 40 ahead and only 20 arrivals an hour must not predict almost no wait
    assert MMc().predict(snap(position=41, staff=3, mean=5.0, arrivals=20.0)) == WaitRange(60, 76, "mmc")


def test_erlang_b_matches_hand_examples():
    assert erlang_b(1, 0.875) == pytest.approx(0.875 / 1.875)  # one doctor: a / (1 + a)
    assert erlang_b(2, 10 / 6) == pytest.approx((25 / 18) / (1 + 10 / 6 + 25 / 18))  # (a^2/2) / (1 + a + a^2/2)


def test_mmc_first_in_line_when_doctors_keep_up():
    # Nobody waiting, so a doctor may be free: every doctor is busy with chance Erlang B = 0.34 (c = 2, 10 an hour,
    # 10-minute consultations), and then the wait is one consultation at rate 0.2 a minute
    assert MMc().predict(snap(position=1, staff=2, mean=10.0, arrivals=10.0)) == WaitRange(0, 2, "mmc")
    assert MMc().predict(snap(position=2, staff=2, mean=10.0, arrivals=10.0)) == WaitRange(4, 14, "mmc")
    assert MMc().predict(snap(position=1, staff=5, mean=5.0, arrivals=1.0)) == WaitRange(0, 0, "mmc")  # quiet


def test_mmc_never_tells_someone_further_back_a_shorter_wait():
    # Found on 1 Dec: with Erlang C, first in line got 21 to 176 minutes while second got 16 to 48
    for staff in (1, 2, 3, 5):
        for mean in (5.0, 10.0, 17.5):
            capacity = staff * 60 / mean
            for load in (0.0, 0.5, 0.9, 0.99, 1.0, 1.5):
                ranges = [MMc().predict(snap(p, staff, mean, load * capacity)) for p in range(1, 31)]
                for before, after in itertools.pairwise(ranges):
                    assert before.low_minutes <= after.low_minutes and before.high_minutes <= after.high_minutes, (
                        staff, mean, load, before, after)


def test_mmc_first_in_line_when_overloaded_waits_for_one_doctor():
    # one exponential at rate c x mu = 0.2 a minute: 25th and 75th percentiles are ln(4/3)/0.2 and ln(4)/0.2
    assert MMc().predict(snap(position=1, staff=2, mean=10.0, arrivals=60.0)) == WaitRange(1, 7, "mmc")


def test_every_range_is_valid_on_random_snapshots():
    rng = random.Random(0)
    for _ in range(300):
        s = snap(rng.randint(1, 300), rng.randint(1, 8), rng.uniform(1, 30), rng.uniform(0, 200))
        for adapter in (Naive(), MMc()):
            r = adapter.predict(s)
            assert 0 <= r.low_minutes <= r.high_minutes


def test_mmc_meets_the_50_ms_budget_at_p95():
    erlang_quantile.cache_clear()
    rng = random.Random(1)
    took = []
    for _ in range(1000):
        s = snap(rng.randint(1, 300), rng.randint(1, 8), rng.uniform(1, 30), rng.uniform(0, 200))
        started = time.perf_counter()
        MMc().predict(s)
        took.append((time.perf_counter() - started) * 1000)
    assert sorted(took)[949] < predictor.BUDGET_MS


# --- The fallback ----------------------------------------------------------------------------------------

class Broken:
    def __init__(self, answer):
        self.answer = answer

    def predict(self, s):
        if isinstance(self.answer, Exception):
            raise self.answer
        return self.answer


@pytest.mark.parametrize("answer", [
    RuntimeError("model crashed"),
    WaitRange(30, 10, "mmc"),     # low above high
    WaitRange(-5, 10, "mmc"),     # negative
    WaitRange(1.5, 10, "mmc"),    # not whole minutes
    WaitRange(1, 10, "guess"),    # not a method the contract knows
])
def test_a_failing_adapter_falls_back_to_naive(monkeypatch, answer):
    monkeypatch.setattr(predictor, "active", Broken(answer))
    assert predictor.predict(snap(position=4, staff=2, mean=10.0)) == WaitRange(15, 25, "naive")


def test_the_learned_model_is_the_default_and_gives_henrys_ranges():
    # The default PREDICTOR is gbm. The two ranges are what intelligence/learned.py's LearnedPredictor gives for
    # the same snapshots (checked on 2,000 random snapshots when this adapter was wired in: none differed).
    assert isinstance(predictor.active, predictor.Learned)
    model = predictor.Learned()
    first = model.predict(QueueSnapshot(1, 0, 4, 5.0, 40.0, 50.0, datetime(2026, 12, 15, 9, 0, tzinfo=UTC)))
    deep = model.predict(QueueSnapshot(60, 40, 3, 5.0, 40.0, 50.0, datetime(2026, 12, 15, 11, 30, tzinfo=UTC)))
    assert first.method == deep.method == "gbm"
    assert 0 <= first.low_minutes <= first.high_minutes < deep.low_minutes <= deep.high_minutes


def test_the_learned_model_answers_a_list_like_one_at_a_time():
    model, rng = predictor.Learned(), random.Random(7)
    snaps = [QueueSnapshot(p, rng.randint(0, p - 1), rng.randint(1, 5), rng.uniform(2, 20), rng.uniform(0, 40),
                           rng.uniform(0, 60), AT + timedelta(minutes=rng.randint(0, 600))) for p in range(1, 41)]
    assert model.predict_many(snaps) == [model.predict(s) for s in snaps]


def test_a_failing_learned_model_falls_back_to_naive_for_the_whole_list(monkeypatch):
    broken = predictor.Learned()
    monkeypatch.setattr(broken, "low", None)  # predict on None raises
    monkeypatch.setattr(predictor, "active", broken)
    assert {r.method for r in predictor.predict_many([snap(position=p) for p in range(1, 6)])} == {"naive"}


def test_a_slow_adapter_is_still_used_and_logged(monkeypatch, caplog):
    # A synchronous call can't be stopped halfway (interface doc), so over the budget is a warning, not a fallback
    def slow(s):
        time.sleep(0.02)
        return WaitRange(1, 2, "mmc")

    monkeypatch.setattr(predictor, "active", type("Slow", (), {"predict": lambda self, s: slow(s)})())
    monkeypatch.setattr(predictor, "BUDGET_MS", 5)
    assert predictor.predict(snap()) == WaitRange(1, 2, "mmc")
    assert "took" in caplog.text and "budget 5 ms" in caplog.text


# --- Waits on tickets ------------------------------------------------------------------------------------

def test_tickets_carry_a_dated_wait_range(board, still_clock, monkeypatch):
    monkeypatch.setattr(predictor, "active", Naive())  # naive, so the expected minutes can be worked out by hand
    for _ in range(3):
        board.desk()
    third = board.queue()[2]
    assert third["position"] == 3
    assert third["predictedWait"] == {  # 3 x 17.5 / 1 = 52.5 minutes, +-25%
        "lowMinutes": 39, "highMinutes": 66, "method": "naive",
        "expectedFrom": (still_clock + timedelta(minutes=39)).isoformat().replace("+00:00", "Z"),
        "expectedTo": (still_clock + timedelta(minutes=66)).isoformat().replace("+00:00", "Z"),
    }
    assert board.get(f"/tickets/{third['id']}").json()["predictedWait"] == third["predictedWait"]


def test_no_wait_without_staff_or_a_place_in_line(board):
    first = board.desk().json()
    board.desk()
    called = board.post(f"/clinics/{board.clinic}/queue/call-next").json()
    assert called["id"] == first["id"] and called["predictedWait"] is None
    assert board.queue()[1]["predictedWait"] is not None
    board.client.patch(f"/clinics/{board.clinic}", json={"staffOnDuty": 0}, headers=board.headers())
    assert [t["predictedWait"] for t in board.queue()] == [None, None]


def test_the_snapshot_counts_arrivals_ahead_and_the_last_hour(board, monkeypatch):
    def see(minutes_ago):
        ticket = board.desk().json()["id"]
        board.post(f"/clinics/{board.clinic}/queue/call-next")
        board.post(f"/tickets/{ticket}/seen")
        with engine.begin() as conn:  # a closed ticket, so the midnight close leaves it alone whatever the hour
            # issued_at moves only for the old one: moving it near midnight would make the ticket yesterday's
            conn.execute(text("""
                update tickets set called_at = now() - make_interval(mins => :m + 10),
                  closed_at = now() - make_interval(mins => :m),
                  issued_at = case when :m > 60 then now() - make_interval(mins => :m + 10) else issued_at end
                where id = :id"""), {"id": ticket, "m": minutes_ago})

    see(5)    # seen and issued within the hour: counts in both hourly figures
    see(120)  # two hours ago: counts in neither
    board.desk()                                                     # arrived
    board.client.post(f"/clinics/{board.clinic}/web-tickets",       # waiting
                      json={"phone": "+233244000111", "travelBand": "30_60", "language": "en"})
    board.desk()                                                     # arrived
    snapshots = []
    monkeypatch.setattr(predictor, "active", type("Spy", (), {
        "predict": lambda self, s: snapshots.append(s) or WaitRange(0, 0, "naive")})())
    board.queue()
    last = snapshots[-1]
    assert (last.position, last.arrived_ahead, last.staff_on_duty) == (3, 1, 1)
    assert (last.arrival_rate_per_hour, last.recent_service_rate) == (4, 1)


def test_the_learned_model_on_a_long_queue_list_stays_quick(board):
    with engine.begin() as conn:
        conn.execute(text("""
            insert into tickets (clinic_id, number, channel, status, language, queue_key, arrived_at)
            select 'demo-opd', n, 'desk', 'arrived', 'en', n * 1000, now()
            from generate_series(1, 150) n"""))
    board.queue()  # the first call warms the model up
    started = time.perf_counter()
    tickets = board.queue()
    took = time.perf_counter() - started
    assert len(tickets) == 150 and {t["predictedWait"]["method"] for t in tickets} == {"gbm"}
    assert took < 1.0, f"the queue list took {took:.2f} s"


def test_mmc_on_a_long_queue_list_stays_quick(board, monkeypatch):
    monkeypatch.setattr(predictor, "active", MMc())
    erlang_quantile.cache_clear()
    with engine.begin() as conn:  # 150 tickets straight into the table, faster than 150 requests
        conn.execute(text("""
            insert into tickets (clinic_id, number, channel, status, language, queue_key, arrived_at)
            select 'demo-opd', n, 'desk', 'arrived', 'en', n * 1000, now()
            from generate_series(1, 150) n"""))
    started = time.perf_counter()
    tickets = board.queue()
    took = time.perf_counter() - started
    assert len(tickets) == 150 and {t["predictedWait"]["method"] for t in tickets} == {"mmc"}
    assert tickets[-1]["predictedWait"]["lowMinutes"] > tickets[0]["predictedWait"]["highMinutes"]
    assert took < 1.0, f"the queue list took {took:.2f} s"


def test_a_tap_through_consultation_does_not_break_mmc(board, monkeypatch, caplog):
    monkeypatch.setattr(predictor, "active", MMc())
    first = board.desk().json()["id"]
    board.desk()
    board.post(f"/clinics/{board.clinic}/queue/call-next")
    board.post(f"/tickets/{first}/seen")  # seen within a second, as in a demo
    assert board.get(f"/clinics/{board.clinic}").json()["meanServiceMinutes"] == 0.0
    assert board.queue()[0]["predictedWait"]["method"] == "mmc"  # the snapshot's mean has a floor of one minute
    assert "failed" not in caplog.text
