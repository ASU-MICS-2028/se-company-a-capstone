"""The predictor port and its adapters (docs/architecture/predictor-interface.md, #46; built in #51).

The queue asks `predict(snapshot)` and never knows which adapter answered. `PREDICTOR` picks one: `naive` (the
default), `mmc` or `gbm`. If the adapter fails or returns a bad range, the naive rule answers instead.
"""

import logging
import math
import os
import time
from dataclasses import dataclass
from datetime import UTC, datetime
from functools import lru_cache
from typing import Literal, Protocol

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


class Learned:
    """Stands in for Henry's model until #9 ships intelligence/models/wait_gbm.joblib (a Should)."""

    def predict(self, s: QueueSnapshot) -> WaitRange:
        raise NotImplementedError("no model file yet: #9 ships wait_gbm.joblib")


ADAPTERS = {"naive": Naive, "mmc": MMc, "gbm": Learned}
active: Predictor = ADAPTERS[os.environ.get("PREDICTOR", "naive")]()  # an unknown name stops the app at start-up
fallback = Naive()


def now() -> datetime:
    """The clock the ranges are dated from. One function, so tests can pin it."""
    return datetime.now(UTC)


def predict(snapshot: QueueSnapshot) -> WaitRange:
    """The active adapter's range, or the naive rule's if the adapter fails or answers nonsense."""
    started = time.perf_counter()
    try:
        r = active.predict(snapshot)
        if not (isinstance(r.low_minutes, int) and isinstance(r.high_minutes, int)
                and 0 <= r.low_minutes <= r.high_minutes and r.method in ADAPTERS):
            raise ValueError(f"bad range {r!r}")
    except Exception as exc:  # noqa: BLE001 (any adapter fault, even an unforeseen one, falls back to naive)
        log.warning("predictor %s failed, the naive rule answered: %s", type(active).__name__, exc)
        return fallback.predict(snapshot)
    took = (time.perf_counter() - started) * 1000
    if took > BUDGET_MS:
        log.warning("predictor %s took %.0f ms (budget %d ms)", type(active).__name__, took, BUDGET_MS)
    return r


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
