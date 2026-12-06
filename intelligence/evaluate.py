"""Score predictors on simulated clinic days.

Metrics (proposal section 3), using the middle of each predicted range as the point guess:
- MAE: mean absolute error in minutes (smaller is better)
- within 15: share of guesses within 15 minutes of the real wait (bigger is better)
- in range: share of real waits that fall inside the predicted range (about 50% is the target for 25th-75th)
- width: average width of the range in minutes

Run: python evaluate.py
"""

from __future__ import annotations

from collections import defaultdict

import numpy as np

from baselines import MMcPredictor, NaivePredictor
from generator import simulate_day
from port import Predictor
from snapshots import Example, build_examples

# Seeds for the days. Training days are kept apart for the learned model (step 3).
TRAIN_SEEDS = range(200)
TEST_SEEDS = range(200, 250)


def make_examples(seeds: range) -> list[Example]:
    examples = []
    for seed in seeds:
        examples.extend(build_examples(simulate_day(seed % 5, seed=seed)))  # Monday to Friday
    return examples


def score(predictor: Predictor, examples: list[Example]) -> dict[str, float]:
    if not examples:
        raise ValueError("no examples to score")
    ranges = [predictor.predict(e.snapshot) for e in examples]
    actual = np.array([e.actual_wait for e in examples])
    low = np.array([r.low_minutes for r in ranges])
    high = np.array([r.high_minutes for r in ranges])
    error = np.abs((low + high) / 2 - actual)
    return {
        "n": len(examples),
        "mae": round(float(error.mean()), 1),
        "within_15": round(float((error <= 15).mean()), 3),
        "in_range": round(float(((actual >= low) & (actual <= high)).mean()), 3),
        "width": round(float((high - low).mean()), 1),
    }


def score_by_staff(predictor: Predictor, examples: list[Example]) -> dict[int, dict[str, float]]:
    groups: dict[int, list[Example]] = defaultdict(list)
    for e in examples:
        groups[e.snapshot.staff_on_duty].append(e)
    return {staff: score(predictor, group) for staff, group in sorted(groups.items())}


def main() -> None:
    test = make_examples(TEST_SEEDS)
    predictors: dict[str, Predictor] = {"naive": NaivePredictor(), "mmc": MMcPredictor()}
    print(f"Test set: {len(test)} patients over {len(TEST_SEEDS)} simulated days\n")
    print(f"{'method':<7}{'MAE':>7}{'within 15':>11}{'in range':>10}{'width':>8}")
    for name, p in predictors.items():
        r = score(p, test)
        print(f"{name:<7}{r['mae']:>7}{r['within_15']:>11}{r['in_range']:>10}{r['width']:>8}")
    print("\nBy doctors on duty (MAE in minutes, patients)")
    for name, p in predictors.items():
        parts = [f"{staff} doctors: {r['mae']} ({r['n']})" for staff, r in score_by_staff(p, test).items()]
        print(f"{name:<7}" + " | ".join(parts))


if __name__ == "__main__":
    main()
