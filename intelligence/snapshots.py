"""Turn a simulated clinic day into (snapshot, real wait) pairs.

For each patient, we record what the backend would know at the moment they join,
and how long they really waited. Baselines and the model are scored on these pairs.
"""

from __future__ import annotations

from dataclasses import dataclass
from datetime import UTC, datetime, timedelta

import numpy as np

from generator import ClinicDay
from port import QueueSnapshot

OPENING_HOUR = 7
# The backend's start-of-day default before any consultation finishes (predictor-interface.md, Inputs).
DEFAULT_MEAN_SERVICE_MINUTES = 17.5
# How many finished consultations the rolling mean uses. ASSUMPTION: #51 sets the real number.
ROLLING_WINDOW = 20
# A Monday, so that adding the weekday gives the right day. Any Monday works.
_A_MONDAY = datetime(2026, 11, 30, tzinfo=UTC)


@dataclass(frozen=True)
class Example:
    snapshot: QueueSnapshot
    actual_wait: float  # minutes from joining until a doctor starts seeing them


def _clock(weekday: int, minutes_after_opening: float) -> datetime:
    return _A_MONDAY + timedelta(days=weekday, hours=OPENING_HOUR, minutes=minutes_after_opening)


def build_examples(day: ClinicDay) -> list[Example]:
    """One example per patient, taken at the moment they join the queue."""
    if not day.visits:
        return []
    arrivals = np.array([v.arrival for v in day.visits])
    starts = np.array([v.start for v in day.visits])  # sorted: first come, first served
    by_end = sorted(day.visits, key=lambda v: v.end)
    ends = np.array([v.end for v in by_end])
    lengths = np.array([v.end - v.start for v in by_end])

    examples = []
    for i, visit in enumerate(day.visits):
        t = visit.arrival
        # People ahead who joined before this patient and are not yet with a doctor.
        already_started = min(int(np.searchsorted(starts, t, side="right")), i)
        ahead = i - already_started

        finished = int(np.searchsorted(ends, t, side="right"))  # consultations finished by t
        recent = lengths[max(0, finished - ROLLING_WINDOW):finished]
        mean_service = float(recent.mean()) if recent.size else DEFAULT_MEAN_SERVICE_MINUTES

        seen_last_hour = finished - int(np.searchsorted(ends, t - 60, side="right"))
        joined_last_hour = (i + 1) - int(np.searchsorted(arrivals, t - 60, side="right"))

        snapshot = QueueSnapshot(
            position=ahead + 1,
            arrived_ahead=ahead,  # everyone in the simulation waits at the clinic
            staff_on_duty=day.doctors_on_duty,
            mean_service_minutes=mean_service,
            recent_service_rate=float(seen_last_hour),
            arrival_rate_per_hour=float(joined_last_hour),
            at=_clock(day.weekday, t),
        )
        examples.append(Example(snapshot, visit.wait))
    return examples
