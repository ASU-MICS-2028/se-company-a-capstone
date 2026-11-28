"""The predictor port, copied from docs/architecture/predictor-interface.md (PR #56).

Keep this file the same as that doc. If the doc changes, change this file to match.
"""

from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime
from typing import Literal, Protocol

# The order the learned model reads its features in (predictor-interface.md, "The learned model's file").
FEATURE_ORDER = (
    "position",
    "arrived_ahead",
    "staff_on_duty",
    "mean_service_minutes",
    "recent_service_rate",
    "arrival_rate_per_hour",
    "hour_of_day",
    "weekday",
)


@dataclass(frozen=True)
class QueueSnapshot:
    position: int  # 1 = first in calling order
    arrived_ahead: int  # arrived tickets ahead of this one
    staff_on_duty: int  # the c in M/M/c; always 1 or more here
    mean_service_minutes: float  # rolling mean of recent consultations; never 0
    recent_service_rate: float  # patients seen in the last 60 minutes
    arrival_rate_per_hour: float  # patients who joined in the last 60 minutes
    at: datetime  # timezone-aware (UTC; Ghana is UTC+0)

    def features(self) -> list[float]:
        """The snapshot as numbers, in FEATURE_ORDER."""
        return [
            self.position,
            self.arrived_ahead,
            self.staff_on_duty,
            self.mean_service_minutes,
            self.recent_service_rate,
            self.arrival_rate_per_hour,
            self.at.hour + self.at.minute / 60 + self.at.second / 3600,
            self.at.weekday(),
        ]


@dataclass(frozen=True)
class WaitRange:
    low_minutes: int  # 0 <= low_minutes <= high_minutes
    high_minutes: int
    method: Literal["naive", "mmc", "gbm"]


class Predictor(Protocol):
    def predict(self, snapshot: QueueSnapshot) -> WaitRange: ...
