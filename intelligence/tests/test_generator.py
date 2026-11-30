import itertools

import numpy as np
import pytest

from generator import ClinicConfig, simulate_day, summarise


def test_same_seed_gives_same_day():
    assert simulate_day(1, seed=42) == simulate_day(1, seed=42)


def test_different_seeds_give_different_days():
    assert simulate_day(1, seed=1) != simulate_day(1, seed=2)


def test_nobody_is_seen_before_arriving_and_visits_take_time():
    day = simulate_day(0, seed=3)
    for v in day.visits:
        assert v.start >= v.arrival
        assert v.end > v.start


def test_a_doctor_never_sees_two_patients_at_once():
    day = simulate_day(0, seed=4)
    for doctor in range(day.doctors_on_duty):
        own = sorted((v for v in day.visits if v.doctor == doctor), key=lambda v: v.start)
        for before, after in itertools.pairwise(own):
            assert after.start >= before.end


def test_first_come_first_served():
    starts = [v.start for v in simulate_day(2, seed=5).visits]
    assert starts == sorted(starts)


def test_arrivals_stay_inside_opening_hours():
    day = simulate_day(1, seed=6)
    assert all(0 <= v.arrival < 9 * 60 for v in day.visits)


def test_average_day_is_close_to_475_patients():
    counts = [len(simulate_day(1, seed=s).visits) for s in range(200)]
    assert abs(np.mean(counts) - 475) < 10


def test_mondays_are_busier():
    monday = np.mean([len(simulate_day(0, seed=s).visits) for s in range(100)])
    tuesday = np.mean([len(simulate_day(1, seed=s).visits) for s in range(100)])
    assert monday > tuesday * 1.1


def test_more_patients_arrive_in_the_first_hour_than_the_last():
    first = last = 0
    for s in range(50):
        for v in simulate_day(2, seed=s).visits:
            first += v.arrival < 60
            last += v.arrival >= 8 * 60
    assert first > 3 * last


def test_at_least_one_doctor_even_if_everyone_is_absent():
    day = simulate_day(1, ClinicConfig(absence_probability=1.0), seed=7)
    assert day.doctors_on_duty == 1


def test_mean_service_time_is_about_five_minutes():
    lengths = [v.end - v.start for s in range(20) for v in simulate_day(1, seed=s).visits]
    assert abs(np.mean(lengths) - 5) < 0.2
    assert min(lengths) >= 1


def test_an_empty_day_is_handled():
    day = simulate_day(1, ClinicConfig(patients_per_day=0), seed=8)
    assert day.visits == []
    assert summarise(day)["patients"] == 0


@pytest.mark.parametrize(
    "bad",
    [
        {"patients_per_day": -1},
        {"hourly_shares": (0.5, 0.4)},
        {"hourly_shares": ()},
        {"doctors_scheduled": 0},
        {"absence_probability": 1.5},
        {"mean_service_minutes": 0},
        {"monday_factor": 0},
    ],
)
def test_bad_settings_are_refused(bad):
    with pytest.raises(ValueError):
        ClinicConfig(**bad)


@pytest.mark.parametrize("weekday", [-1, 7])
def test_bad_weekday_is_refused(weekday):
    with pytest.raises(ValueError):
        simulate_day(weekday)
