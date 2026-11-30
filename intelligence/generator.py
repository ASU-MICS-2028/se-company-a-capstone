"""Synthetic clinic days for the Twɛn wait-time model (issue #9).

No real patient data. Every number here is either a published aggregate
(cited in the proposal, section 7) or an assumption marked ASSUMPTION.

One simulated day:
  1. Arrivals: a Poisson count for each opening hour, spread evenly inside the hour.
     More patients come early (dawn peak) and on Mondays.
  2. Doctors: some scheduled doctors are absent; at least one is always on duty.
  3. Queue: first come, first served. Each patient goes to the first free doctor.
     A patient's wait is the time from arrival until a doctor starts seeing them.

Times are minutes after opening (0 = 07:00).
"""

from __future__ import annotations

from dataclasses import dataclass, field

import numpy as np

# Share of the day's patients who arrive in each opening hour, 07:00 to 16:00.
# ASSUMPTION: shape of a dawn peak (proposal ref [1]); to be checked against published summaries.
DAWN_PEAK = (0.22, 0.18, 0.14, 0.11, 0.09, 0.08, 0.07, 0.06, 0.05)


@dataclass(frozen=True)
class ClinicConfig:
    patients_per_day: float = 475.0  # Obuasi figure, proposal ref [6]
    hourly_shares: tuple[float, ...] = DAWN_PEAK
    monday_factor: float = 1.2  # ASSUMPTION: Mondays about 20% busier (proposal ref [1])
    doctors_scheduled: int = 5  # Obuasi figure, proposal ref [6]
    absence_probability: float = 0.1  # ASSUMPTION: chance each doctor misses a given day
    mean_service_minutes: float = 5.0  # Obuasi figure, proposal ref [6]
    sd_service_minutes: float = 2.5  # ASSUMPTION: consultations vary, but less than exponential
    min_service_minutes: float = 1.0  # ASSUMPTION: no consultation is shorter than this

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
        if not 0 <= self.absence_probability <= 1:
            raise ValueError("absence_probability must be between 0 and 1")
        if self.mean_service_minutes <= 0 or self.sd_service_minutes < 0:
            raise ValueError("service minutes must be positive")
        if self.min_service_minutes < 0:
            raise ValueError("min_service_minutes must be 0 or more")


@dataclass(frozen=True)
class Visit:
    patient: int  # 0, 1, 2 ... in arrival order
    arrival: float  # minutes after opening
    start: float  # when a doctor starts seeing them
    end: float  # when the consultation finishes
    doctor: int  # which doctor (0 to doctors_on_duty - 1)

    @property
    def wait(self) -> float:
        return self.start - self.arrival


@dataclass(frozen=True)
class ClinicDay:
    weekday: int  # 0 = Monday ... 6 = Sunday
    doctors_on_duty: int
    visits: list[Visit] = field(default_factory=list)


def _arrivals(cfg: ClinicConfig, weekday: int, rng: np.random.Generator) -> np.ndarray:
    """Arrival times for one day, sorted. A Poisson count per hour, uniform inside the hour."""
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

    arrivals = _arrivals(cfg, weekday, rng)
    service = _service_minutes(cfg, len(arrivals), rng)

    free_at = np.zeros(doctors)  # when each doctor next becomes free
    visits = []
    for i, (arrival, length) in enumerate(zip(arrivals, service)):
        doctor = int(np.argmin(free_at))  # first free doctor
        start = max(arrival, free_at[doctor])
        end = start + length
        free_at[doctor] = end
        visits.append(Visit(i, float(arrival), float(start), float(end), doctor))

    return ClinicDay(weekday=weekday, doctors_on_duty=doctors, visits=visits)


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
