"""Turn a simulated clinic day into (snapshot, real wait) pairs.

For each patient, we record what the backend would know at the moment they take a ticket,
and how long they really waited. Baselines and the model are scored on these pairs.

What the backend can and cannot see (this is what makes the problem hard):
- It sees every open ticket, including phone joiners who are not here yet and never will be
  (ASSUMPTION: staff leave a no-show's ticket open; tickets close at midnight).
- It sees which tickets have checked in (`arrived_ahead`).
- It sees the day's staff count, set once by staff. ASSUMPTION: staff do not change it for late starts
  or breaks, so the model has to learn those from the clock.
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
    actual_wait: float  # minutes from taking the ticket until a doctor starts seeing them


def _clock(weekday: int, minutes_after_opening: float) -> datetime:
    return _A_MONDAY + timedelta(days=weekday, hours=OPENING_HOUR, minutes=minutes_after_opening)


def build_examples(day: ClinicDay) -> list[Example]:
    """One example per patient who was seen, taken at the moment they took their ticket."""
    if not day.visits:
        return []
    # Every ticket of the day, including no-shows (start = infinity: never called).
    joined = np.array([v.ticket_time for v in day.visits] + list(day.no_shows))
    arrival = np.array([v.arrival for v in day.visits] + [np.inf] * len(day.no_shows))
    start = np.array([v.start for v in day.visits] + [np.inf] * len(day.no_shows))
    priority = np.array([v.priority for v in day.visits] + [False] * len(day.no_shows))

    by_end = sorted(day.visits, key=lambda v: v.end)
    ends = np.array([v.end for v in by_end])
    lengths = np.array([v.end - v.start for v in by_end])
    joined_sorted = np.sort(joined)

    examples = []
    for i, visit in enumerate(day.visits):
        t = joined[i]
        # Open tickets ahead in calling order: took a ticket earlier and not called yet.
        # A priority patient is only behind other priority patients.
        ahead = (joined < t) & (start > t)
        if visit.priority:
            ahead &= priority
        here = ahead & (arrival <= t)

        finished = int(np.searchsorted(ends, t, side="right"))  # consultations finished by t
        recent = lengths[max(0, finished - ROLLING_WINDOW):finished]
        mean_service = float(recent.mean()) if recent.size else DEFAULT_MEAN_SERVICE_MINUTES

        seen_last_hour = finished - int(np.searchsorted(ends, t - 60, side="right"))
        joined_last_hour = int(np.searchsorted(joined_sorted, t, side="right")
                               - np.searchsorted(joined_sorted, t - 60, side="right"))

        snapshot = QueueSnapshot(
            position=int(ahead.sum()) + 1,
            arrived_ahead=int(here.sum()),
            staff_on_duty=day.doctors_on_duty,
            mean_service_minutes=mean_service,
            recent_service_rate=float(seen_last_hour),
            arrival_rate_per_hour=float(joined_last_hour),
            at=_clock(day.weekday, t),
        )
        examples.append(Example(snapshot, visit.wait))
    return examples
