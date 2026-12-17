"""The predictor port and its adapters (docs/architecture/predictor-interface.md, #46; built in #51).

The queue asks `predict(snapshot)` and never knows which adapter answered. `PREDICTOR` picks one: `gbm` (the
default, Henry's learned model from #9), `mmc` or `naive`. If the adapter fails or returns a bad range, the naive rule
answers instead, and the ticket's `method` says so.
"""

import json
import logging
import math
import os
import time
from dataclasses import dataclass
from datetime import UTC, datetime
from functools import lru_cache
from pathlib import Path
from typing import Literal, Protocol

# One OpenMP thread per prediction. scikit-learn's default (every core) made one prediction take 50 ms instead of
# 1.5 ms, and requests on uvicorn's threads then fought over the cores. The Docker image already sets this; here it
# also covers uvicorn started by hand, scripts/demo.sh and the experiment stacks. Must run before scikit-learn loads.
os.environ.setdefault("OMP_NUM_THREADS", "1")

log = logging.getLogger("twen.predictor")

BUDGET_MS = 50  # the interface doc's p95 budget; a slower answer is still used, and logged


@dataclass(frozen=True)
class QueueSnapshot:
    position: int  # 1 = first in calling order
    arrived_ahead: int  # arrived tickets ahead of this one; only these can be called next
    staff_on_duty: int  # the c in M/M/c; always 1 or more here
    mean_service_minutes: float  # rolling mean of recent consultations; never 0
    recent_service_rate: float  # patients seen in the last 60 minutes
    arrival_rate_per_hour: float  # patients who joined in the last 60 minutes
    at: datetime  # timezone-aware (UTC; Ghana is UTC+0)


@dataclass(frozen=True)
class WaitRange:
    low_minutes: int  # 0 <= low_minutes <= high_minutes
    high_minutes: int
    method: Literal["naive", "mmc", "gbm"]


class Predictor(Protocol):
    def predict(self, snapshot: QueueSnapshot) -> WaitRange: ...


class Naive:
    """position x mean service time / staff on duty, with a band of +-25% (the interface doc's rule)."""

    def predict(self, s: QueueSnapshot) -> WaitRange:
        w = s.position * s.mean_service_minutes / s.staff_on_duty
        return WaitRange(math.floor(0.75 * w), math.ceil(1.25 * w), "naive")


class MMc:
    """M/M/c: c = staff on duty, arrivals from the last hour, service rate from the rolling mean.

    Henry's rule (decisions/2026-11-28-mmc-baseline-range.md, PR #72) with Joseph's two fixes from his review of
    #72 and one more, all in decisions/2026-12-01-mmc-adapter-counts-everyone-ahead.md. The range is the 25th to
    75th percentile of the wait:
    - Anyone ahead, or the doctors can't keep up: all c doctors are busy, and the patient goes in when `position`
      more consultations have finished, at rate c x mu (an Erlang distribution).
    - Nobody ahead and the doctors keep up (arrivals slower than c x mu): a doctor may be free. All c are busy with
      chance Erlang B, and then the wait is one consultation at rate c x mu.
    """

    def predict(self, s: QueueSnapshot) -> WaitRange:
        c, mu, lam = s.staff_on_duty, 1.0 / s.mean_service_minutes, s.arrival_rate_per_hour / 60.0
        if s.position == 1 and lam < c * mu:
            low, high = first_in_line_wait(c, lam, mu)
        else:
            low, high = erlang_quantile(s.position, c * mu, 0.25), erlang_quantile(s.position, c * mu, 0.75)
        return WaitRange(math.floor(low), math.ceil(high), "mmc")


# The model files evaluate.py writes. The image copies them to /app/models (backend/Dockerfile).
MODEL_DIR = Path(os.environ.get("TWEN_WAIT_MODEL_DIR", Path(__file__).resolve().parents[2] / "intelligence" / "models"))


class Learned:
    """Henry's conformalised gradient-boosting range (#9): the 10th to 90th percentile, each end moved out by the
    calibration minutes in wait_gbm.json. Why: decisions/2026-12-15-serve-a-conformal-gbm-10th-to-90th-percentile-range.md

    The inputs are intelligence/port.py's 8 features plus the 3 that intelligence/models.py `with_derived` adds,
    in the order wait_gbm.json lists. Loads our own file once, at start-up: joblib can run code stored in a file,
    so never point TWEN_WAIT_MODEL_DIR at an upload or a URL.
    """

    def __init__(self, folder: Path = MODEL_DIR) -> None:
        import joblib
        import sklearn

        meta = json.loads((folder / "wait_gbm.json").read_text())
        if meta["scikit_learn"] != sklearn.__version__:  # a model loaded by another version can answer wrongly
            raise RuntimeError(f"wait_gbm.joblib was saved with scikit-learn {meta['scikit_learn']}, "
                               f"this is {sklearn.__version__}: pin the same version in requirements.txt")
        bundle = joblib.load(folder / "wait_gbm.joblib")
        self.low, self.high, self.offset = bundle["low"], bundle["high"], float(meta["conformal_minutes"])

    def predict(self, s: QueueSnapshot) -> WaitRange:
        return self.predict_many([s])[0]

    def predict_many(self, snapshots: list[QueueSnapshot]) -> list[WaitRange]:
        """A whole queue in one call: scikit-learn takes about 6 ms a call, so one call per ticket is too slow."""
        import numpy as np

        x = np.array([features(s) for s in snapshots], dtype=float)
        lows = np.maximum(0.0, self.low.predict(x) - self.offset)
        highs = np.maximum(lows, self.high.predict(x) + self.offset)
        return [WaitRange(math.floor(lo), math.ceil(hi), "gbm") for lo, hi in zip(lows, highs, strict=True)]


def features(s: QueueSnapshot) -> list[float]:
    """The model's 11 inputs, in wait_gbm.json's order: the port's 8, then the 3 that `with_derived` adds."""
    per_doctor = s.mean_service_minutes / s.staff_on_duty
    return [s.position, s.arrived_ahead, s.staff_on_duty, s.mean_service_minutes, s.recent_service_rate,
            s.arrival_rate_per_hour, s.at.hour + s.at.minute / 60 + s.at.second / 3600, s.at.weekday(),
            s.position * per_doctor, s.arrived_ahead * per_doctor, mmc_median(s)]


def mmc_median(s: QueueSnapshot) -> float:
    """The M/M/c median, as intelligence/models.py `mmc_quantiles` works it out for the model's input."""
    c, mu, lam = s.staff_on_duty, 1.0 / s.mean_service_minutes, s.arrival_rate_per_hour / 60.0
    if s.position == 1 and lam < c * mu:
        busy, rate = erlang_b(c, lam / mu), c * mu
        return 0.0 if 0.5 <= 1.0 - busy else math.log(busy / 0.5) / rate
    return erlang_quantile(s.position, c * mu, 0.5)


ADAPTERS = {"naive": Naive, "mmc": MMc, "gbm": Learned}
active: Predictor = ADAPTERS[os.environ.get("PREDICTOR", "gbm")]()  # an unknown name stops the app at start-up
fallback = Naive()


def now() -> datetime:
    """The clock the ranges are dated from. One function, so tests can pin it."""
    return datetime.now(UTC)


def predict(snapshot: QueueSnapshot) -> WaitRange:
    """The active adapter's range, or the naive rule's if the adapter fails or answers nonsense."""
    return predict_many([snapshot])[0]


def predict_many(snapshots: list[QueueSnapshot]) -> list[WaitRange]:
    """One range per snapshot. An adapter with `predict_many` answers the list in one call; any fault or bad range
    and the naive rule answers the whole list instead."""
    if not snapshots:
        return []
    started = time.perf_counter()
    try:
        many = getattr(active, "predict_many", None)
        ranges = many(snapshots) if many else [active.predict(s) for s in snapshots]
        for r in ranges:
            if not (isinstance(r.low_minutes, int) and isinstance(r.high_minutes, int)
                    and 0 <= r.low_minutes <= r.high_minutes and r.method in ADAPTERS):
                raise ValueError(f"bad range {r!r}")
    except Exception as exc:  # noqa: BLE001 (any adapter fault, even an unforeseen one, falls back to naive)
        log.warning("predictor %s failed, the naive rule answered: %s", type(active).__name__, exc)
        return [fallback.predict(s) for s in snapshots]
    took = (time.perf_counter() - started) * 1000
    if took > BUDGET_MS:
        log.warning("predictor %s took %.0f ms (budget %d ms)", type(active).__name__, took, BUDGET_MS)
    return ranges


# --- Queueing maths (erlang_quantile is copied from Henry's intelligence/baselines.py, PR #72, so the backend
# has no import from another workstream's folder) --------------------------------------------------

def erlang_b(c: int, offered_load: float) -> float:
    """Chance all c doctors are busy given nobody is waiting: (a^c / c!) / sum of a^k / k! for k = 0..c.

    By the usual recurrence, which can't overflow: B(0) = 1, B(k) = a B(k-1) / (k + a B(k-1)).
    """
    b = 1.0
    for k in range(1, c + 1):
        b = offered_load * b / (k + offered_load * b)
    return b


def first_in_line_wait(c: int, lam: float, mu: float) -> tuple[float, float]:
    """25th and 75th percentile when nobody waits ahead: P(wait > t) = B x e^(-c mu t), with B = erlang_b."""
    busy, rate = erlang_b(c, lam / mu), c * mu

    def quantile(p: float) -> float:
        return 0.0 if p <= 1.0 - busy else math.log(busy / (1.0 - p)) / rate

    return quantile(0.25), quantile(0.75)


@lru_cache(maxsize=4096)  # a queue list asks for the same few (shape, rate) pairs again and again
def erlang_quantile(shape: int, rate: float, p: float) -> float:
    """The p-th quantile of the sum of `shape` exponential times with this rate, by bisection on the CDF."""
    def cdf(t: float) -> float:
        if t <= 0:
            return 0.0
        x = rate * t
        return 1.0 - sum(math.exp(-x + j * math.log(x) - math.lgamma(j + 1)) for j in range(shape))

    lo, hi = 0.0, (shape + 10 * math.sqrt(shape) + 10) / rate
    for _ in range(40):  # hi / 2^40 is far below the whole minute we round to
        mid = (lo + hi) / 2
        lo, hi = (mid, hi) if cdf(mid) < p else (lo, mid)
    return hi
