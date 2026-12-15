import math
import random
import time
from datetime import UTC, datetime
from pathlib import Path

import numpy as np
import pytest

from baselines import MMcPredictor, NaivePredictor
from evaluate import make_examples
from models import (
    COLUMNS,
    PointModel,
    QuantileModel,
    apply_offsets,
    conformal_offsets,
    erlang_b,
    interval_score,
    mmc_quantiles,
    naive_quantiles,
    pinball,
    score,
    to_arrays,
    with_derived,
)
from port import QueueSnapshot

MODELS = Path(__file__).parent.parent / "models"


def _x(rows):
    return np.array(rows, dtype=float)


def _snap(position, ahead, staff, mean, seen, joined, hour=9, minute=0):
    return QueueSnapshot(position, ahead, staff, mean, seen, joined, datetime(2026, 12, 14, hour, minute, tzinfo=UTC))


# --- the baselines as arrays match the port adapters ---

def test_naive_arrays_match_the_port_adapter():
    s = _snap(9, 9, 3, 10.0, 0, 0)
    q = naive_quantiles(_x([s.features()]))
    r = NaivePredictor().predict(s)
    assert (math.floor(q[0.25][0]), math.ceil(q[0.75][0])) == (r.low_minutes, r.high_minutes)


def test_mmc_arrays_match_the_port_adapter_when_anyone_is_ahead():
    rng = random.Random(1)
    for _ in range(50):
        s = _snap(rng.randint(2, 80), 0, rng.randint(1, 6), rng.uniform(2, 25), 0, rng.uniform(0, 120))
        q = mmc_quantiles(_x([s.features()]), (0.25, 0.75))
        r = MMcPredictor().predict(s)
        assert math.floor(q[0.25][0]) == r.low_minutes
        assert abs(math.ceil(q[0.75][0]) - r.high_minutes) <= 1  # bisection vs exact quantile


def test_mmc_first_in_line_uses_erlang_b_like_the_backend():
    # Interface doc example (decisions/2026-12-01-...): 1 doctor, 17.5 min, 3 arrivals an hour -> 0 to 11 min.
    q = mmc_quantiles(_x([_snap(1, 0, 1, 17.5, 0, 3).features()]), (0.25, 0.75))
    assert (math.floor(q[0.25][0]), math.ceil(q[0.75][0])) == (0, 11)
    assert erlang_b(np.array([1.0]), np.array([2.0]))[0] == pytest.approx(2 / 3)


def test_derived_inputs_are_the_baselines():
    x = _x([_snap(10, 4, 2, 6.0, 0, 30).features()])
    xd = with_derived(x)
    assert xd.shape[1] == len(COLUMNS)
    assert xd[0, 8] == 30.0 and xd[0, 9] == 12.0  # 10 x 6 / 2 and 4 x 6 / 2


# --- metrics, worked by hand ---

def test_pinball_by_hand():
    y = np.array([10.0, 0.0])
    assert pinball(y, np.array([0.0, 0.0]), 0.9) == pytest.approx(4.5)  # 0.9 x 10 / 2
    assert pinball(y, np.array([10.0, 10.0]), 0.9) == pytest.approx(0.5)  # 0.1 x 10 / 2


def test_interval_score_by_hand():
    # Range 0-10, alpha 0.2: inside costs the width; 5 above costs 10 + 2/0.2 x 5 = 60.
    assert interval_score(np.array([5.0]), np.array([0.0]), np.array([10.0]), 0.2) == pytest.approx(10)
    assert interval_score(np.array([15.0]), np.array([0.0]), np.array([10.0]), 0.2) == pytest.approx(60)


def test_score_counts_under_and_over_predictions():
    y = np.array([0.0, 20.0, 40.0, 60.0])
    r = score(y, np.array([0.0, 0.0, 50.0, 80.0]))  # errors 0, -20, +10, +20
    assert r["mae"] == pytest.approx(12.5)
    assert r["under"] == 0.25 and r["under_by_tol"] == 0.25 and r["over_by_tol"] == 0.25
    assert r["within_tol"] == 0.5
    with pytest.raises(ValueError):
        score(np.array([]), np.array([]))


def test_conformal_offset_reaches_the_target_on_its_own_data():
    rng = np.random.default_rng(0)
    y = rng.exponential(30, 2000)
    q = {0.1: np.full(2000, 20.0), 0.25: np.full(2000, 25.0), 0.75: np.full(2000, 30.0), 0.9: np.full(2000, 35.0)}
    shifted = apply_offsets(q, conformal_offsets(q, y))
    assert np.mean((y >= shifted[0.25]) & (y <= shifted[0.75])) >= 0.5
    assert np.mean((y >= shifted[0.1]) & (y <= shifted[0.9])) >= 0.8


# --- the learned models ---

@pytest.fixture(scope="module")
def small_data():
    return to_arrays(make_examples(range(12))), to_arrays(make_examples(range(12, 16)))


def test_quantile_model_ranges_are_ordered_and_beat_naive(small_data):
    (xt, yt), (xs, ys) = small_data
    q = QuantileModel("gbm").fit(xt, yt).predict(xs)
    assert np.all(q[0.1] <= q[0.25]) and np.all(q[0.25] <= q[0.5]) and np.all(q[0.75] <= q[0.9])
    assert np.all(q[0.1] >= 0)
    assert score(ys, q[0.5])["mae"] < score(ys, naive_quantiles(xs)[0.5])["mae"]


def test_point_and_linear_models_fit_and_predict(small_data):
    (xt, yt), (xs, _) = small_data
    assert PointModel().fit(xt, yt).predict(xs).min() >= 0
    lin = QuantileModel("linear", qs=(0.25, 0.75), linear_rows=500).fit(xt, yt).predict(xs)
    assert np.all(lin[0.25] <= lin[0.75])


# --- the served model (the committed file) ---

@pytest.fixture(scope="module")
def served():
    from learned import LearnedPredictor

    return LearnedPredictor(MODELS)


def test_served_model_gives_valid_ranges_that_grow_with_the_line(served):
    rng = random.Random(3)
    for _ in range(200):
        pos = rng.randint(1, 300)
        s = _snap(pos, rng.randint(0, pos - 1), rng.randint(1, 6), rng.uniform(1, 25), rng.uniform(0, 80),
                  rng.uniform(0, 150), hour=rng.randint(7, 15), minute=rng.randint(0, 59))
        r = served.predict(s)
        assert r.method == "gbm" and isinstance(r.low_minutes, int) and 0 <= r.low_minutes <= r.high_minutes
    short = served.predict(_snap(2, 2, 4, 5.0, 40, 50))
    long = served.predict(_snap(150, 120, 4, 5.0, 40, 50))
    assert long.high_minutes > short.high_minutes


def test_served_model_meets_the_50_ms_budget(served):
    rng = random.Random(4)
    snaps = [_snap(rng.randint(1, 200), 0, rng.randint(1, 5), rng.uniform(2, 20), 30, 40) for _ in range(1000)]
    took = []
    for s in snaps:
        t = time.perf_counter()
        served.predict(s)
        took.append((time.perf_counter() - t) * 1000)
    assert np.percentile(took, 95) < 50


def test_served_model_refuses_another_scikit_learn_version(tmp_path):
    import json
    import shutil

    from learned import LearnedPredictor

    shutil.copy(MODELS / "wait_gbm.joblib", tmp_path)
    meta = json.loads((MODELS / "wait_gbm.json").read_text())
    meta["scikit_learn"] = "0.0.1"
    (tmp_path / "wait_gbm.json").write_text(json.dumps(meta))
    with pytest.raises(RuntimeError):
        LearnedPredictor(tmp_path)
