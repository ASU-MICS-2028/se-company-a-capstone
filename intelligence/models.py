"""Every wait-time method as arrays, and the metrics that compare them (issue #9).

The port (port.py) answers one snapshot with whole minutes. For the offline comparison we work on
arrays of snapshots and keep the minutes as decimals, so rounding does not blur small differences.

Each method gives, for every snapshot, a point guess and some quantiles of the wait:
- naive: position x mean service / staff; its "range" is the interface doc's +-25% band.
- mmc: Erlang quantiles, with the backend's accepted rule for the first in line (Erlang B,
  decisions/2026-12-01-mmc-adapter-counts-everyone-ahead.md).
- gbm_point: gradient boosting on squared error (one number, no range).
- gbm_quantile: one gradient-boosting model per quantile (pinball loss).
- linear_quantile: linear quantile regression on the same inputs (Sun et al. 2012 style).
- *_conformal: the quantile ranges widened or narrowed on held-out calibration days so that the
  share of waits inside matches the target (conformalised quantile regression, Romano et al. 2019).
"""

from __future__ import annotations

from collections.abc import Iterable

import numpy as np
from scipy.stats import gamma
from sklearn.ensemble import HistGradientBoostingRegressor
from sklearn.linear_model import QuantileRegressor

from port import FEATURE_ORDER
from snapshots import Example

QUANTILES = (0.1, 0.25, 0.5, 0.75, 0.9)
INTERVALS = {"50": (0.25, 0.75), "80": (0.1, 0.9)}  # central ranges: target share inside
DERIVED = ("naive_minutes", "naive_arrived_minutes", "mmc_median_minutes")
COLUMNS = FEATURE_ORDER + DERIVED

_POS, _ARR, _STAFF, _MEAN, _SEEN, _JOINED, _HOUR, _WEEKDAY = range(len(FEATURE_ORDER))


def to_arrays(examples: Iterable[Example]) -> tuple[np.ndarray, np.ndarray]:
    """The eight port features (FEATURE_ORDER) and the real waits."""
    examples = list(examples)
    x = np.array([e.snapshot.features() for e in examples], dtype=float).reshape(-1, len(FEATURE_ORDER))
    return x, np.array([e.actual_wait for e in examples], dtype=float)


def with_derived(x: np.ndarray) -> np.ndarray:
    """Add the two baselines' own answers as inputs (Ang et al. 2016 use queueing estimates this way).

    Trees cannot multiply and divide features, so we hand them position x mean / staff directly.
    """
    per_doctor = x[:, _MEAN] / x[:, _STAFF]
    return np.column_stack([x, x[:, _POS] * per_doctor, x[:, _ARR] * per_doctor,
                            mmc_quantiles(x, (0.5,))[0.5]])


# --- the two baselines -----------------------------------------------------------------------

def naive_quantiles(x: np.ndarray) -> dict[float, np.ndarray]:
    w = x[:, _POS] * x[:, _MEAN] / x[:, _STAFF]
    return {0.25: 0.75 * w, 0.5: w, 0.75: 1.25 * w}


def erlang_b(c: np.ndarray, load: np.ndarray) -> np.ndarray:
    """Chance all c doctors are busy given nobody waits (the backend's recurrence, vectorised)."""
    b = np.ones_like(load, dtype=float)
    for k in range(1, int(c.max()) + 1):
        b = np.where(k <= c, load * b / (k + load * b), b)
    return b


def mmc_quantiles(x: np.ndarray, qs: Iterable[float] = QUANTILES) -> dict[float, np.ndarray]:
    c, pos = x[:, _STAFF], x[:, _POS]
    mu, lam = 1.0 / x[:, _MEAN], x[:, _JOINED] / 60.0
    rate = c * mu
    first = (pos == 1) & (lam < rate)
    busy = erlang_b(c, lam / mu)
    out = {}
    for p in qs:
        queued = gamma.ppf(p, a=pos, scale=1.0 / rate)
        with np.errstate(divide="ignore", invalid="ignore"):
            free_first = np.where(p <= 1 - busy, 0.0, np.log(busy / (1 - p)) / rate)
        out[p] = np.where(first, free_first, queued)
    return out


# --- learned models --------------------------------------------------------------------------

def _gbm(loss: str, quantile: float | None = None, seed: int = 0) -> HistGradientBoostingRegressor:
    # Modest settings: a few seconds on a laptop. Early stopping uses 10% of the training rows.
    kw = {"quantile": quantile} if quantile is not None else {}
    return HistGradientBoostingRegressor(loss=loss, max_iter=300, learning_rate=0.1, max_leaf_nodes=31,
                                         min_samples_leaf=40, early_stopping=True, random_state=seed, **kw)


class QuantileModel:
    """One regressor per quantile. `kind` is 'gbm' or 'linear'. Quantiles never cross: they are sorted."""

    def __init__(self, kind: str = "gbm", qs: Iterable[float] = QUANTILES, seed: int = 0,
                 linear_rows: int = 4000) -> None:
        self.kind, self.qs, self.seed, self.linear_rows = kind, tuple(qs), seed, linear_rows
        self.models: dict[float, object] = {}

    def fit(self, x: np.ndarray, y: np.ndarray) -> QuantileModel:
        xd = with_derived(x)
        if self.kind == "linear":
            # ponytail: linear programme on a sample; it is slow on all rows and gains little from more.
            pick = np.random.default_rng(self.seed).permutation(len(y))[: self.linear_rows]
            xd, y = xd[pick], y[pick]
        for q in self.qs:
            m = (_gbm("quantile", q, self.seed) if self.kind == "gbm"
                 else QuantileRegressor(quantile=q, alpha=0.0, solver="highs"))
            self.models[q] = m.fit(xd, y)
        return self

    def predict(self, x: np.ndarray) -> dict[float, np.ndarray]:
        xd = with_derived(x)
        raw = np.sort(np.column_stack([np.maximum(self.models[q].predict(xd), 0) for q in self.qs]), axis=1)
        return {q: raw[:, k] for k, q in enumerate(self.qs)}


class PointModel:
    def __init__(self, seed: int = 0) -> None:
        self.model = _gbm("squared_error", seed=seed)

    def fit(self, x: np.ndarray, y: np.ndarray) -> PointModel:
        self.model.fit(with_derived(x), y)
        return self

    def predict(self, x: np.ndarray) -> np.ndarray:
        return np.maximum(self.model.predict(with_derived(x)), 0)


def conformal_offsets(q: dict[float, np.ndarray], y: np.ndarray) -> dict[str, float]:
    """How many minutes to move each range's ends out (or in, if negative) so the target share falls inside.

    Conformalised quantile regression (Romano et al. 2019): score = max(low - y, y - high) on calibration
    days, and the offset is that score's ceil((n + 1)(1 - alpha)) / n quantile.
    """
    out = {}
    for name, (lo, hi) in INTERVALS.items():
        if lo not in q or hi not in q:
            continue
        scores = np.maximum(q[lo] - y, y - q[hi])
        level = min(1.0, np.ceil((len(y) + 1) * (hi - lo)) / len(y))
        out[name] = float(np.quantile(scores, level))
    return out


def apply_offsets(q: dict[float, np.ndarray], offsets: dict[str, float]) -> dict[float, np.ndarray]:
    out = dict(q)
    for name, e in offsets.items():
        lo, hi = INTERVALS[name]
        out[lo], out[hi] = np.maximum(q[lo] - e, 0), np.maximum(q[hi] + e, 0)
    return out


# --- metrics ---------------------------------------------------------------------------------

def pinball(y: np.ndarray, pred: np.ndarray, q: float) -> float:
    """Quantile (pinball) loss, Koenker and Bassett 1978. Smaller is better."""
    d = y - pred
    return float(np.mean(np.maximum(q * d, (q - 1) * d)))


def interval_score(y: np.ndarray, lo: np.ndarray, hi: np.ndarray, alpha: float) -> float:
    """Width plus a penalty for each miss (Gneiting and Raftery 2007). Smaller is better."""
    return float(np.mean((hi - lo) + 2 / alpha * (lo - y) * (y < lo) + 2 / alpha * (y - hi) * (y > hi)))


def score(y: np.ndarray, point: np.ndarray, q: dict[float, np.ndarray] | None = None,
          tolerance: float = 15.0) -> dict[str, float]:
    """All the numbers for one method. `tolerance` is the 'close enough' band in minutes."""
    if len(y) == 0:
        raise ValueError("no examples to score")
    err = point - y
    r: dict[str, float] = {
        "n": len(y),
        "mae": float(np.mean(np.abs(err))),
        "within_tol": float(np.mean(np.abs(err) <= tolerance)),
        "under": float(np.mean(err < 0)),  # waited longer than the point guess (Pak et al. 2021)
        "under_by_tol": float(np.mean(err < -tolerance)),
        "over_by_tol": float(np.mean(err > tolerance)),  # told to come back too late: may miss the call
    }
    q = q or {}
    shared = [p for p in (0.25, 0.5, 0.75) if p in q]
    if len(shared) == 3:
        r["pinball_25_50_75"] = float(np.mean([pinball(y, q[p], p) for p in shared]))
    for name, (lo, hi) in INTERVALS.items():
        if lo in q and hi in q:
            r[f"cover_{name}"] = float(np.mean((y >= q[lo]) & (y <= q[hi])))
            r[f"width_{name}"] = float(np.mean(q[hi] - q[lo]))
            r[f"iscore_{name}"] = interval_score(y, q[lo], q[hi], 1 - (hi - lo))
            r[f"below_{name}"] = float(np.mean(y < q[lo]))  # seen before the range starts: could miss the call
            r[f"above_{name}"] = float(np.mean(y > q[hi]))  # waited past the range's end
    return r
