"""Synthetic clinic days for the Twɛn wait-time model (issue #9).

No real patient data. Every number here is either a published aggregate
(cited in the proposal, section 7) or an assumption marked ASSUMPTION.

One simulated day:
  1. Tickets: a Poisson count for each opening hour, spread evenly inside the hour.
     More patients join early (dawn peak) and on Mondays (Korle-Bu [1]; Jimma, Ethiopia).
  2. Some tickets are taken by phone (USSD or web) before leaving home. Those patients reach the
     clinic later, and some never come.
  3. Doctors: some scheduled doctors are absent; at least one is always on duty. Doctors start after
     the doors open and each takes one break.
  4. Queue: when a doctor is free, they call the next patient who is physically there, in ticket
     order, except that priority patients (pregnant, older person, disability, emergency) go first.
     So a phone joiner who arrives late slots in by ticket time, ahead of later tickets.
     A patient's wait is the time from taking the ticket until a doctor starts seeing them.

Times are minutes after opening (0 = 07:00).

`SIMPLE` switches every realistic effect off; it is the first generator (everyone walks in, nobody
leaves, doctors start at opening and never pause, strict first come first served).
"""

from __future__ import annotations

import heapq
from dataclasses import dataclass, field, replace

import numpy as np

# Share of the day's tickets taken in each opening hour, 07:00 to 16:00.
# ASSUMPTION: shape of a dawn peak. Korle-Bu [1] reports that 43.4% arrived early in the morning;
# 0.22 + 0.18 = 40% in the first two hours is close to that.
DAWN_PEAK = (0.22, 0.18, 0.14, 0.11, 0.09, 0.08, 0.07, 0.06, 0.05)


@dataclass(frozen=True)
class ClinicConfig:
    patients_per_day: float = 475.0  # Obuasi figure, proposal ref [6]
    hourly_shares: tuple[float, ...] = DAWN_PEAK
    monday_factor: float = 1.2  # ASSUMPTION: Mondays about 20% busier (Monday predicts long waits, ref [1])
    doctors_scheduled: int = 5  # Obuasi figure, proposal ref [6]
    absence_probability: float = 0.1  # ASSUMPTION: chance each doctor misses a given day
    mean_service_minutes: float = 5.0  # Obuasi figure, proposal ref [6]; see decisions/ for 17.5
    sd_service_minutes: float = 2.5  # ASSUMPTION: consultations vary, but less than exponential
    min_service_minutes: float = 1.0  # ASSUMPTION: no consultation is shorter than this
    # Realistic effects (issue #9, "Still to do" item 2). Set to 0 to switch one off.
    phone_share: float = 0.3  # ASSUMPTION: share of tickets taken by phone or web before leaving home
    phone_travel_minutes: float = 60.0  # ASSUMPTION: mean time from a phone ticket to reaching the clinic
    no_show_probability: float = 0.15  # ASSUMPTION: share of phone joiners who never come
    priority_share: float = 0.08  # ASSUMPTION: share of patients staff move to the front (fixed reasons)
    doctor_start_minutes: tuple[float, float] = (30.0, 90.0)  # ASSUMPTION: doctors start 07:30 to 08:30
    break_window: tuple[float, float] = (270.0, 390.0)  # ASSUMPTION: a break starts 11:30 to 13:30
    break_minutes: float = 30.0  # ASSUMPTION: one 30-minute break per doctor

    def __post_init__(self) -> None:
        if self.patients_per_day < 0:
            raise ValueError("patients_per_day must be 0 or more")
        if not self.hourly_shares or any(s < 0 for s in self.hourly_shares):
            raise ValueError("hourly_shares must be a non-empty list of shares 0 or more")
        if abs(sum(self.hourly_shares) - 1.0) > 1e-6:
            raise ValueError("hourly_shares must add up to 1")
        if self.monday_factor <= 0:
            raise ValueError("monday_factor must be more than 0")
        if self.doctors_scheduled < 1:
            raise ValueError("doctors_scheduled must be 1 or more")
        for name in ("absence_probability", "phone_share", "no_show_probability", "priority_share"):
            if not 0 <= getattr(self, name) <= 1:
                raise ValueError(f"{name} must be between 0 and 1")
        if self.mean_service_minutes <= 0 or self.sd_service_minutes < 0:
            raise ValueError("service minutes must be positive")
        if self.min_service_minutes < 0:
            raise ValueError("min_service_minutes must be 0 or more")
        if self.phone_travel_minutes < 0 or self.break_minutes < 0:
            raise ValueError("travel and break minutes must be 0 or more")
        for lo, hi in (self.doctor_start_minutes, self.break_window):
            if not 0 <= lo <= hi:
                raise ValueError("windows must be (low, high) with 0 <= low <= high")


# The first generator: every realistic effect off.
SIMPLE = ClinicConfig(phone_share=0.0, no_show_probability=0.0, priority_share=0.0,
                      doctor_start_minutes=(0.0, 0.0), break_minutes=0.0)


@dataclass(frozen=True)
class Visit:
    patient: int  # 0, 1, 2 ... in ticket order
    arrival: float  # when they are physically at the clinic, minutes after opening
    start: float  # when a doctor starts seeing them
    end: float  # when the consultation finishes
    doctor: int  # which doctor (0 to doctors_on_duty - 1)
    joined: float = -1.0  # when they took the ticket; walk-ins join on arrival (-1 means "same as arrival")
    priority: bool = False  # moved to the front by staff
    remote: bool = False  # took the ticket by phone or web

    @property
    def ticket_time(self) -> float:
        return self.arrival if self.joined < 0 else self.joined

    @property
    def wait(self) -> float:
        """Minutes from taking the ticket until a doctor starts seeing them (what Twɛn predicts)."""
        return self.start - self.ticket_time


@dataclass(frozen=True)
class ClinicDay:
    weekday: int  # 0 = Monday ... 6 = Sunday
    doctors_on_duty: int
    visits: list[Visit] = field(default_factory=list)
    no_shows: list[float] = field(default_factory=list)  # ticket times of phone joiners who never came


def _arrivals(cfg: ClinicConfig, weekday: int, rng: np.random.Generator) -> np.ndarray:
    """Ticket times for one day, sorted. A Poisson count per hour, uniform inside the hour."""
    daily = cfg.patients_per_day * (cfg.monday_factor if weekday == 0 else 1.0)
    times = []
    for hour, share in enumerate(cfg.hourly_shares):
        n = rng.poisson(daily * share)
        times.append(60 * hour + 60 * rng.random(n))
    return np.sort(np.concatenate(times)) if times else np.array([])


def _service_minutes(cfg: ClinicConfig, n: int, rng: np.random.Generator) -> np.ndarray:
    """Consultation lengths: lognormal with the configured mean and spread, never below the minimum."""
    if cfg.sd_service_minutes == 0:
        return np.full(n, max(cfg.mean_service_minutes, cfg.min_service_minutes))
    # Turn the wanted mean and standard deviation into the lognormal's own two parameters.
    variance_ratio = (cfg.sd_service_minutes / cfg.mean_service_minutes) ** 2
    sigma = np.sqrt(np.log1p(variance_ratio))
    mu = np.log(cfg.mean_service_minutes) - sigma**2 / 2
    return np.maximum(rng.lognormal(mu, sigma, n), cfg.min_service_minutes)


def simulate_day(weekday: int, cfg: ClinicConfig | None = None, seed: int | None = None) -> ClinicDay:
    """Simulate one clinic day. The same seed always gives the same day."""
    if not 0 <= weekday <= 6:
        raise ValueError("weekday must be 0 (Monday) to 6 (Sunday)")
    cfg = cfg or ClinicConfig()
    rng = np.random.default_rng(seed)

    present = int((rng.random(cfg.doctors_scheduled) >= cfg.absence_probability).sum())
    doctors = max(present, 1)  # the clinic never runs with nobody; the predictor port assumes 1 or more

    joined = _arrivals(cfg, weekday, rng)
    n = len(joined)
    service = _service_minutes(cfg, n, rng)
    remote = rng.random(n) < cfg.phone_share
    # ASSUMPTION: travel time is exponential, so most come soon and a few come very late.
    travel = rng.exponential(cfg.phone_travel_minutes, n) if cfg.phone_travel_minutes > 0 else np.zeros(n)
    arrival = np.where(remote, joined + travel, joined)
    shows = ~remote | (rng.random(n) >= cfg.no_show_probability)
    priority = rng.random(n) < cfg.priority_share

    starts_at = rng.uniform(*cfg.doctor_start_minutes, doctors)
    break_at = rng.uniform(*cfg.break_window, doctors)
    on_break = np.zeros(doctors, dtype=bool)  # True once the doctor has had their break

    # Patients who will come, in the order they reach the clinic.
    by_arrival = sorted((i for i in range(n) if shows[i]), key=lambda i: arrival[i])
    doctor_free = [(float(starts_at[d]), d) for d in range(doctors)]
    heapq.heapify(doctor_free)
    waiting: list[tuple[int, float, int]] = []  # (0 if priority else 1, ticket time, patient)
    nxt = 0
    visits = []
    while nxt < len(by_arrival) or waiting:
        t, d = heapq.heappop(doctor_free)
        if not on_break[d] and t >= break_at[d] and cfg.break_minutes > 0:
            on_break[d] = True  # the doctor finishes the current patient, then takes the break
            heapq.heappush(doctor_free, (t + cfg.break_minutes, d))
            continue
        if not waiting:  # nobody here: the doctor waits for the next patient to walk in
            t = max(t, float(arrival[by_arrival[nxt]]))
        while nxt < len(by_arrival) and arrival[by_arrival[nxt]] <= t:
            i = by_arrival[nxt]
            heapq.heappush(waiting, (0 if priority[i] else 1, float(joined[i]), i))
            nxt += 1
        _, _, i = heapq.heappop(waiting)
        end = t + float(service[i])
        visits.append(Visit(i, float(arrival[i]), t, end, d, float(joined[i]), bool(priority[i]),
                            bool(remote[i])))
        heapq.heappush(doctor_free, (end, d))

    visits.sort(key=lambda v: v.patient)
    # Renumber so patient ids run 0, 1, 2 ... over the patients who came, in ticket order.
    visits = [replace(v, patient=k) for k, v in enumerate(visits)]
    no_shows = [float(joined[i]) for i in range(n) if not shows[i]]
    return ClinicDay(weekday=weekday, doctors_on_duty=doctors, visits=visits, no_shows=no_shows)


def summarise(day: ClinicDay) -> dict[str, float]:
    """A few numbers to compare against published summaries."""
    waits = np.array([v.wait for v in day.visits])
    if waits.size == 0:
        return {"patients": 0, "doctors": day.doctors_on_duty, "mean_wait": 0.0,
                "max_wait": 0.0, "share_wait_120_plus": 0.0}
    return {
        "patients": int(waits.size),
        "doctors": day.doctors_on_duty,
        "mean_wait": round(float(waits.mean()), 1),
        "max_wait": round(float(waits.max()), 1),
        "share_wait_120_plus": round(float((waits >= 120).mean()), 3),
    }


if __name__ == "__main__":
    names = ["Mon", "Tue", "Wed", "Thu", "Fri"]
    for weekday, name in enumerate(names):
        print(name, summarise(simulate_day(weekday, seed=weekday)))
