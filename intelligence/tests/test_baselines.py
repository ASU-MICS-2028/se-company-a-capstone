import math
import random
from datetime import UTC, datetime

import pytest

from baselines import MMcPredictor, NaivePredictor, erlang_c, erlang_quantile
from evaluate import score
from generator import ClinicConfig, simulate_day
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


# --- Erlang C and the Erlang quantile ---

def test_erlang_c_with_one_doctor_is_the_utilisation():
    assert erlang_c(1, 0.6) == pytest.approx(0.6)


def test_erlang_c_worked_example():
    # c = 2, load 1: (1/2 / 0.5) / (1 + 1 + 1) = 1/3
    assert erlang_c(2, 1.0) == pytest.approx(1 / 3)


def test_erlang_c_with_no_load_is_zero():
    assert erlang_c(4, 0.0) == 0.0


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


def test_mmc_overloaded_with_a_free_doctor_predicts_no_wait():
    assert MMcPredictor().predict(snap(position=2, staff=3, arrivals=100.0)) == WaitRange(0, 0, "mmc")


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
    day = simulate_day(1, seed=11)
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


def test_position_counts_people_still_waiting():
    # One doctor, fixed 10-minute consultations, three patients arriving together:
    # each one has everybody before them still waiting.
    cfg = ClinicConfig(doctors_scheduled=1, absence_probability=0, sd_service_minutes=0,
                       mean_service_minutes=10)
    day = simulate_day(1, cfg, seed=1)
    examples = build_examples(day)
    late = [e for e in examples if e.actual_wait > 60]
    assert late and all(e.snapshot.position > 6 for e in late)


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
