import math
import random
from datetime import UTC, datetime

import pytest

from baselines import MMcPredictor, NaivePredictor, erlang_b, erlang_quantile
from evaluate import score
from generator import SIMPLE, ClinicConfig, ClinicDay, Visit, simulate_day
from port import FEATURE_ORDER, QueueSnapshot, WaitRange
from snapshots import DEFAULT_MEAN_SERVICE_MINUTES, Example, build_examples

AT = datetime(2026, 11, 30, 9, 30, tzinfo=UTC)  # a Monday, 09:30


def snap(position=1, staff=3, mean=5.0, arrivals=30.0, seen=30.0):
    return QueueSnapshot(position, position - 1, staff, mean, seen, arrivals, AT)


# --- naive ---

def test_naive_matches_the_interface_doc_example():
    # predictor-interface.md: 26 x 5 / 3 = 43.3 minutes, band +-25%
    r = NaivePredictor().predict(snap(position=26, staff=3, mean=5.0))
    assert r == WaitRange(32, 55, "naive")


# --- Erlang B and the Erlang quantile ---

def test_erlang_b_with_one_doctor_is_load_over_one_plus_load():
    # c = 1, load 0.6: 0.6 / (1 + 0.6) = 0.375
    assert erlang_b(1, 0.6) == pytest.approx(0.375)


def test_erlang_b_worked_example():
    # c = 2, load 1: (1/2) / (1 + 1 + 1/2) = 0.2
    assert erlang_b(2, 1.0) == pytest.approx(0.2)


def test_erlang_b_with_no_load_is_zero():
    assert erlang_b(4, 0.0) == 0.0


def test_first_in_line_is_never_told_longer_than_second():
    # Eric's review: with 1 doctor, 17.5-minute consultations and 3 arrivals an hour, the old Erlang C rule
    # told position 1 "21 to 176" and position 2 "16 to 48". Now position 1 gets 0 to 11.
    p = MMcPredictor()
    first = p.predict(snap(position=1, staff=1, mean=17.5, arrivals=3.0))
    second = p.predict(snap(position=2, staff=1, mean=17.5, arrivals=3.0))
    assert (first.low_minutes, first.high_minutes) == (0, 11)
    assert first.high_minutes <= second.high_minutes


def test_erlang_quantile_of_one_exponential_is_its_median():
    assert erlang_quantile(1, 0.2, 0.5) == pytest.approx(math.log(2) / 0.2, rel=1e-6)


def test_erlang_quantile_grows_with_shape():
    assert erlang_quantile(10, 1.0, 0.5) < erlang_quantile(20, 1.0, 0.5)


# --- M/M/c ---

def test_mmc_quiet_clinic_predicts_no_wait():
    assert MMcPredictor().predict(snap(position=1, staff=5, arrivals=1.0)) == WaitRange(0, 0, "mmc")


def test_mmc_overloaded_uses_position():
    p = MMcPredictor()
    # 3 doctors at 12 an hour each = 36 an hour; 100 an hour is overloaded
    near = p.predict(snap(position=10, staff=3, arrivals=100.0))
    far = p.predict(snap(position=40, staff=3, arrivals=100.0))
    assert far.low_minutes > near.high_minutes


def test_mmc_waits_for_ahead_plus_one_endings_when_all_doctors_are_busy():
    # Review example: 5 doctors, 10-minute consultations, 9 ahead, overloaded.
    # The patient starts at the 10th ending; endings come at 5 x 1/10 = 0.5 a minute.
    r = MMcPredictor().predict(snap(position=10, staff=5, mean=10.0, arrivals=100.0))
    assert r == WaitRange(15, 24, "mmc")


def test_mmc_fewer_ahead_than_doctors_still_waits_when_overloaded():
    # The old rule said 0-0 here, though every doctor is busy.
    r = MMcPredictor().predict(snap(position=5, staff=5, mean=5.0, arrivals=100.0))
    assert r.high_minutes > 0


def test_mmc_uses_the_line_even_in_a_quiet_hour():
    # 40 ahead, only 20 arrivals in the last hour: the old rule predicted 0-2.
    r = MMcPredictor().predict(snap(position=41, staff=3, mean=5.0, arrivals=20.0))
    assert r.low_minutes >= 50


def test_every_range_is_valid_on_random_snapshots():
    rng = random.Random(0)
    for _ in range(300):
        s = snap(
            position=rng.randint(1, 300),
            staff=rng.randint(1, 8),
            mean=rng.uniform(1, 30),
            arrivals=rng.uniform(0, 200),
        )
        for p in (NaivePredictor(), MMcPredictor()):
            r = p.predict(s)
            assert 0 <= r.low_minutes <= r.high_minutes


# --- snapshots ---

def test_examples_describe_the_moment_each_patient_joins():
    day = simulate_day(1, SIMPLE, seed=11)
    examples = build_examples(day)
    assert len(examples) == len(day.visits)
    first = examples[0].snapshot
    assert first.position == 1
    assert first.mean_service_minutes == DEFAULT_MEAN_SERVICE_MINUTES  # nobody has finished yet
    assert first.at.hour == 7 and first.at.weekday() == 1
    for e, v in zip(examples, day.visits, strict=True):
        assert e.actual_wait == v.wait
        assert e.snapshot.arrived_ahead == e.snapshot.position - 1
        assert e.snapshot.arrival_rate_per_hour >= 1  # includes this patient


def test_position_counts_only_people_still_waiting():
    # A day built by hand: one doctor, 10-minute consultations.
    #   P0 joins at 0, seen 0-10.  P1 joins at 1, seen 10-20.
    #   P2 joins at 2, seen 20-30. P3 joins at 15, seen 30-40.
    # At 1, P0 is already with the doctor, so P1 is first in line (position 1).
    # At 15, P0 and P1 have started; only P2 is waiting, so P3 is position 2.
    # Counting everyone who joined earlier would give 1, 2, 3, 4 instead.
    day = ClinicDay(weekday=1, doctors_on_duty=1, visits=[
        Visit(0, 0.0, 0.0, 10.0, 0),
        Visit(1, 1.0, 10.0, 20.0, 0),
        Visit(2, 2.0, 20.0, 30.0, 0),
        Visit(3, 15.0, 30.0, 40.0, 0),
    ])
    examples = build_examples(day)
    assert [e.snapshot.position for e in examples] == [1, 1, 2, 2]
    assert [e.actual_wait for e in examples] == [0.0, 9.0, 18.0, 15.0]
    assert [e.snapshot.recent_service_rate for e in examples] == [0, 0, 0, 1]  # P0 finished at 10


def test_open_tickets_of_absent_patients_count_in_position_but_not_arrived_ahead():
    # P0 took a phone ticket at 0 and reaches the clinic at 30. P1 walks in at 5; nobody else is here,
    # so P1 is seen first. A no-show took a ticket at 2. One doctor, starts at 5.
    day = ClinicDay(weekday=1, doctors_on_duty=1, no_shows=[2.0], visits=[
        Visit(0, 30.0, 30.0, 40.0, 0, joined=0.0, remote=True),
        Visit(1, 5.0, 5.0, 15.0, 0),
    ])
    p0, p1 = (e.snapshot for e in build_examples(day))
    assert (p0.position, p0.arrived_ahead) == (1, 0)
    assert (p1.position, p1.arrived_ahead) == (3, 0)  # P0 and the no-show are ahead, neither is here
    assert [e.actual_wait for e in build_examples(day)] == [30.0, 0.0]


def test_a_priority_patient_is_only_behind_other_priority_patients():
    day = ClinicDay(weekday=1, doctors_on_duty=1, visits=[
        Visit(0, 0.0, 0.0, 10.0, 0),
        Visit(1, 1.0, 30.0, 40.0, 0),
        Visit(2, 2.0, 10.0, 20.0, 0, priority=True),
        Visit(3, 3.0, 20.0, 30.0, 0, priority=True),
    ])
    # P2 jumps P1 (position 1, not 2); P3 is behind P2 only.
    assert [e.snapshot.position for e in build_examples(day)] == [1, 1, 1, 2]


def test_empty_day_gives_no_examples():
    assert build_examples(simulate_day(1, ClinicConfig(patients_per_day=0), seed=1)) == []


def test_features_follow_the_agreed_order():
    f = snap(position=4, staff=2).features()
    assert len(f) == len(FEATURE_ORDER)
    assert f[FEATURE_ORDER.index("hour_of_day")] == 9.5
    assert f[FEATURE_ORDER.index("weekday")] == 0


# --- scoring ---

class _Perfect:
    def __init__(self, waits):
        self.waits = waits

    def predict(self, s):
        w = round(self.waits[s])
        return WaitRange(w, w, "naive")


def test_a_perfect_predictor_scores_zero_error():
    examples = [Example(snap(position=i), float(i)) for i in range(1, 30)]
    result = score(_Perfect({e.snapshot: e.actual_wait for e in examples}), examples)
    assert result["mae"] == 0 and result["within_15"] == 1 and result["in_range"] == 1


def test_scoring_nothing_is_refused():
    with pytest.raises(ValueError):
        score(NaivePredictor(), [])
