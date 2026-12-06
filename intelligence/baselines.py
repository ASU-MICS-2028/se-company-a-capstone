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


def erlang_c(c: int, offered_load: float) -> float:
    """Chance an arriving patient has to wait at all (Erlang C). Needs offered_load < c."""
    if offered_load <= 0:
        return 0.0
    rho = offered_load / c
    # Work in logs so large c and load do not overflow.
    log_terms = [k * math.log(offered_load) - math.lgamma(k + 1) for k in range(c)]
    log_last = c * math.log(offered_load) - math.lgamma(c + 1) - math.log(1 - rho)
    top = max(log_terms + [log_last])
    total = sum(math.exp(x - top) for x in log_terms) + math.exp(log_last - top)
    return math.exp(log_last - top) / total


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

    - Nobody ahead and the doctors keep up (lambda < c*mu): steady-state Erlang C.
      P(wait > t) = C * exp(-(c*mu - lambda) * t), and the range is its 25th to 75th percentile.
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
            low, high = self._steady_state(c, lam, mu)
        else:
            low, high = self._given_position(c, mu, ahead)
        return WaitRange(math.floor(low), max(math.ceil(high), math.floor(low)), "mmc")

    @staticmethod
    def _steady_state(c: int, lam: float, mu: float) -> tuple[float, float]:
        chance_wait = erlang_c(c, lam / mu)
        theta = c * mu - lam

        def quantile(p: float) -> float:
            no_wait = 1.0 - chance_wait  # P(wait = 0)
            return 0.0 if p <= no_wait else math.log(chance_wait / (1.0 - p)) / theta

        return quantile(LOW_QUANTILE), quantile(HIGH_QUANTILE)

    @staticmethod
    def _given_position(c: int, mu: float, ahead: int) -> tuple[float, float]:
        shape, rate = ahead + 1, c * mu  # this patient starts at the (ahead + 1)th consultation ending
        return erlang_quantile(shape, rate, LOW_QUANTILE), erlang_quantile(shape, rate, HIGH_QUANTILE)
