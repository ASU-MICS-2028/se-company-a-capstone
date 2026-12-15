import itertools

import numpy as np
import pytest

from generator import SIMPLE, ClinicConfig, simulate_day, summarise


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
    starts = [v.start for v in simulate_day(2, SIMPLE, seed=5).visits]
    assert starts == sorted(starts)


def test_tickets_are_taken_inside_opening_hours():
    day = simulate_day(1, seed=6)
    assert all(0 <= v.ticket_time < 9 * 60 for v in day.visits)
    assert all(0 <= t < 9 * 60 for t in day.no_shows)


def test_average_day_is_close_to_475_patients():
    counts = [len(simulate_day(1, seed=s).visits) + len(simulate_day(1, seed=s).no_shows) for s in range(200)]
    assert abs(np.mean(counts) - 475) < 10


def test_mondays_are_busier():
    monday = np.mean([len(simulate_day(0, seed=s).visits) for s in range(100)])
    tuesday = np.mean([len(simulate_day(1, seed=s).visits) for s in range(100)])
    assert monday > tuesday * 1.1


def test_more_patients_arrive_in_the_first_hour_than_the_last():
    first = last = 0
    for s in range(50):
        for v in simulate_day(2, seed=s).visits:
            first += v.ticket_time < 60
            last += v.ticket_time >= 8 * 60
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
        {"phone_share": 1.5},
        {"no_show_probability": -0.1},
        {"break_window": (300.0, 200.0)},
        {"phone_travel_minutes": -1},
    ],
)
def test_bad_settings_are_refused(bad):
    with pytest.raises(ValueError):
        ClinicConfig(**bad)


@pytest.mark.parametrize("weekday", [-1, 7])
def test_bad_weekday_is_refused(weekday):
    with pytest.raises(ValueError):
        simulate_day(weekday)


# --- realistic effects (issue #9, item 2) ---

def _days(cfg=None, n=30):
    return [simulate_day(s % 5, cfg, seed=s) for s in range(n)]


def test_simple_config_is_strict_first_come_first_served_with_walk_ins_only():
    for day in _days(SIMPLE, 5):
        assert day.no_shows == []
        assert all(not v.remote and not v.priority and v.ticket_time == v.arrival for v in day.visits)


def test_phone_joiners_reach_the_clinic_after_their_ticket_and_some_never_come():
    days = _days()
    remote = [v for d in days for v in d.visits if v.remote]
    assert remote and all(v.arrival >= v.ticket_time for v in remote)
    walk_ins = [v for d in days for v in d.visits if not v.remote]
    assert all(v.arrival == v.ticket_time for v in walk_ins)
    no_shows = sum(len(d.no_shows) for d in days)
    assert 0.05 < no_shows / (no_shows + len(remote)) < 0.25  # 15% configured


def test_nobody_is_called_before_reaching_the_clinic():
    for day in _days():
        assert all(v.start >= v.arrival for v in day.visits)


def test_doctors_start_late_and_take_a_break():
    cfg = ClinicConfig(doctor_start_minutes=(60.0, 60.0), break_window=(300.0, 300.0), break_minutes=45.0)
    day = simulate_day(1, cfg, seed=9)
    assert min(v.start for v in day.visits) >= 60
    for doctor in range(day.doctors_on_duty):
        own = sorted((v for v in day.visits if v.doctor == doctor), key=lambda v: v.start)
        gaps = [after.start - before.end for before, after in itertools.pairwise(own) if before.end >= 300]
        assert gaps and gaps[0] >= 45  # the first gap after the break time is the break


def test_priority_patients_wait_less():
    days = _days(ClinicConfig(phone_share=0.0, priority_share=0.2))
    pri = [v.wait for d in days for v in d.visits if v.priority]
    other = [v.wait for d in days for v in d.visits if not v.priority]
    assert np.mean(pri) < 0.5 * np.mean(other)


def test_calibration_share_waiting_two_hours_is_near_korle_bu():
    # Korle-Bu: 56.4% waited 120 minutes or more, and Monday predicted longer waits (proposal ref [1]).
    waits, mondays = [], []
    for day in _days(n=100):
        for v in day.visits:
            waits.append(v.wait)
            mondays.append(day.weekday == 0)
    waits, mondays = np.array(waits), np.array(mondays)
    assert 0.45 < np.mean(waits >= 120) < 0.65
    assert np.mean(waits[mondays] >= 120) > np.mean(waits[~mondays] >= 120)
