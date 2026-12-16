"""The two baselines the learned model must beat (proposal section 3; predictor-interface.md).

- Naive: position x mean service time / staff, with a +-25% band. Exactly as predictor-interface.md says.
- M/M/c: queueing theory. Its range is our choice, because the interface doc leaves it open
  (see decisions/2026-11-28-mmc-baseline-range.md).
"""

from __future__ import annotations

import math

from port import QueueSnapshot, WaitRange

LOW_QUANTILE = 0.25
HIGH_QUANTILE = 0.75


class NaivePredictor:
    def predict(self, s: QueueSnapshot) -> WaitRange:
        w = s.position * s.mean_service_minutes / s.staff_on_duty
        return WaitRange(math.floor(0.75 * w), math.ceil(1.25 * w), "naive")


def erlang_b(c: int, offered_load: float) -> float:
    """Chance all c doctors are busy, given nobody is waiting (Erlang B).

    By the usual recurrence, which cannot overflow: B(0) = 1, B(k) = a B(k-1) / (k + a B(k-1)).
    """
    b = 1.0
    for k in range(1, c + 1):
        b = offered_load * b / (k + offered_load * b)
    return b


def erlang_quantile(shape: int, rate: float, p: float) -> float:
    """The p-th quantile of the sum of `shape` exponential times, each with this rate.

    Found by bisection on the CDF: P(X <= t) = 1 - sum_{j < shape} e^(-rt) (rt)^j / j!.
    """
    def cdf(t: float) -> float:
        if t <= 0:
            return 0.0
        x = rate * t
        tail = sum(math.exp(-x + j * math.log(x) - math.lgamma(j + 1)) for j in range(shape))
        return 1.0 - tail

    lo, hi = 0.0, (shape + 10 * math.sqrt(shape) + 10) / rate
    for _ in range(60):
        mid = (lo + hi) / 2
        if cdf(mid) < p:
            lo = mid
        else:
            hi = mid
    return hi


class MMcPredictor:
    """M/M/c with c = staff on duty, arrival rate from the last hour, service rate from the rolling mean.

    `position` counts only people waiting (nobody already with a doctor), so k = position - 1 people
    are ahead in the line.

    - Nobody ahead and the doctors keep up (lambda < c*mu): a doctor may be free. All c are busy with
      chance B (Erlang B), and then the wait is one consultation at rate c*mu, so
      P(wait > t) = B * exp(-c*mu*t). The range is its 25th to 75th percentile. We use Erlang B, not
      Erlang C, because Erlang C is the wait of a random newcomer who may find a queue, and here we
      know nobody is waiting (same rule as backend/app/predictor.py; Eric's review of #9).
    - Anyone ahead, or overloaded: use the place in line. With all c doctors busy, consultations end
      at rate c*mu, and this patient starts at the (k + 1)th ending. So the wait is the time for
      k + 1 consultations to finish at rate c*mu (an Erlang distribution).
    """

    def predict(self, s: QueueSnapshot) -> WaitRange:
        c = s.staff_on_duty
        mu = 1.0 / s.mean_service_minutes  # consultations per minute per doctor
        lam = s.arrival_rate_per_hour / 60.0  # arrivals per minute
        ahead = s.position - 1
        if ahead == 0 and lam < c * mu:
            low, high = self._first_in_line(c, lam, mu)
        else:
            low, high = self._given_position(c, mu, ahead)
        return WaitRange(math.floor(low), max(math.ceil(high), math.floor(low)), "mmc")

    @staticmethod
    def _first_in_line(c: int, lam: float, mu: float) -> tuple[float, float]:
        busy, rate = erlang_b(c, lam / mu), c * mu

        def quantile(p: float) -> float:
            return 0.0 if p <= 1.0 - busy else math.log(busy / (1.0 - p)) / rate

        return quantile(LOW_QUANTILE), quantile(HIGH_QUANTILE)

    @staticmethod
    def _given_position(c: int, mu: float, ahead: int) -> tuple[float, float]:
        shape, rate = ahead + 1, c * mu  # this patient starts at the (ahead + 1)th consultation ending
        return erlang_quantile(shape, rate, LOW_QUANTILE), erlang_quantile(shape, rate, HIGH_QUANTILE)
