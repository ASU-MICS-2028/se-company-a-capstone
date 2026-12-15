"""Compare every wait-time method on simulated days, under several generator settings, and on real data.

Days are split, never patients: training days fit the models, calibration days set the conformal
offsets, and test days are only scored. All numbers land in results/results.json (RESULTS.md says
where each one in the docs comes from).

Run:  python evaluate.py                       (about a minute; 2 CPU threads)
      TWEN_BANK_DIR=<folder> python evaluate.py (adds the real call-centre check, see realdata.py)
      python evaluate.py --quick                (fewer days; for a smoke test)
"""

from __future__ import annotations

import json
import os
import sys
from dataclasses import replace
from datetime import date
from pathlib import Path

import numpy as np

from generator import SIMPLE, ClinicConfig, simulate_day
from models import (
    COLUMNS,
    PointModel,
    QuantileModel,
    apply_offsets,
    conformal_offsets,
    mmc_quantiles,
    naive_quantiles,
    to_arrays,
)
from models import score as score_arrays
from port import Predictor
from snapshots import Example, build_examples

HERE = Path(__file__).parent
# Seeds for the days (weekday = seed % 5, Monday to Friday).
TRAIN_SEEDS = range(150)
CAL_SEEDS = range(150, 200)
TEST_SEEDS = range(200, 250)

BASE = ClinicConfig()
# Sensitivity: change one assumption at a time from BASE (RESULTS.md, sensitivity).
SCENARIOS = {
    "base (realistic, 5 min)": BASE,
    "simple (first generator)": SIMPLE,
    "17.5 min consultations": replace(BASE, mean_service_minutes=17.5, sd_service_minutes=8.75,
                                      patients_per_day=475 * 5 / 17.5),
    "no phone joiners": replace(BASE, phone_share=0.0),
    "60% phone joiners": replace(BASE, phone_share=0.6),
    "30% no-shows": replace(BASE, no_show_probability=0.3),
    "no late start or break": replace(BASE, doctor_start_minutes=(0.0, 0.0), break_minutes=0.0),
    "no priority moves": replace(BASE, priority_share=0.0),
}


def make_examples(seeds: range, cfg: ClinicConfig | None = None) -> list[Example]:
    examples = []
    for seed in seeds:
        examples.extend(build_examples(simulate_day(seed % 5, cfg, seed=seed)))
    return examples


def score(predictor: Predictor, examples: list[Example]) -> dict[str, float]:
    """Score a port adapter (whole minutes) the way the first evaluation did."""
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


def compare(train, cal, test, tolerance: float = 15.0, linear: bool = True) -> tuple[dict, dict]:
    """Fit on train, calibrate on cal, score every method on test. Returns (scores, fitted models)."""
    (xt, yt), (xc, yc), (xs, ys) = train, cal, test
    gq = QuantileModel("gbm").fit(xt, yt)
    point = PointModel().fit(xt, yt)
    fitted = {"gbm_quantile": gq, "gbm_point": point}
    preds = {
        "naive": naive_quantiles(xs),
        "mmc": mmc_quantiles(xs),
        "gbm_point": {0.5: point.predict(xs)},
        "gbm_quantile": gq.predict(xs),
    }
    offsets = {"gbm_quantile": conformal_offsets(gq.predict(xc), yc)}
    preds["gbm_quantile_conformal"] = apply_offsets(preds["gbm_quantile"], offsets["gbm_quantile"])
    if linear:
        lq = QuantileModel("linear").fit(xt, yt)
        fitted["linear_quantile"] = lq
        preds["linear_quantile"] = lq.predict(xs)
        offsets["linear_quantile"] = conformal_offsets(lq.predict(xc), yc)
        preds["linear_quantile_conformal"] = apply_offsets(preds["linear_quantile"], offsets["linear_quantile"])
    scores = {}
    for name, q in preds.items():
        # The point guess: the median where there is one (all methods here have 0.5).
        r = score_arrays(ys, q[0.5], q if len(q) > 1 else None, tolerance)
        scores[name] = {k: round(v, 3) if isinstance(v, float) else v for k, v in r.items()}
    fitted["offsets"] = offsets
    return scores, fitted


def by_position_band(x: np.ndarray, y: np.ndarray, models: dict) -> dict:
    """MAE by how many are ahead, for the figure: does the learned model win early or late in the line?"""
    bands = [(1, 10), (11, 50), (51, 100), (101, 200), (201, 10_000)]
    preds = {"naive": naive_quantiles(x)[0.5], "mmc": mmc_quantiles(x, (0.5,))[0.5],
             "gbm_quantile": models["gbm_quantile"].predict(x)[0.5]}
    out = {}
    for lo, hi in bands:
        m = (x[:, 0] >= lo) & (x[:, 0] <= hi)
        if m.any():
            out[f"{lo}-{hi}"] = {"n": int(m.sum()),
                                 **{k: round(float(np.mean(np.abs(p[m] - y[m]))), 1) for k, p in preds.items()}}
    return out


def calibration_summary(cfg: ClinicConfig, seeds: range) -> dict:
    waits, monday, early, n = [], [], [], 0
    for s in seeds:
        day = simulate_day(s % 5, cfg, seed=s)
        n += len(day.visits) + len(day.no_shows)
        for v in day.visits:
            waits.append(v.wait)
            monday.append(day.weekday == 0)
            early.append(v.ticket_time < 60)
    w, mo, ea = np.array(waits), np.array(monday), np.array(early)
    return {"days": len(seeds), "tickets_per_day": round(n / len(seeds), 1),
            "mean_wait": round(float(w.mean()), 1), "median_wait": round(float(np.median(w)), 1),
            "share_120_plus": round(float(np.mean(w >= 120)), 3),
            "share_120_plus_monday": round(float(np.mean(w[mo] >= 120)), 3),
            "share_120_plus_other_days": round(float(np.mean(w[~mo] >= 120)), 3),
            "share_120_plus_first_hour": round(float(np.mean(w[ea] >= 120)), 3),
            "share_120_plus_later": round(float(np.mean(w[~ea] >= 120)), 3)}


def bank_check(folder: Path) -> dict:
    from realdata import day_arrays, read_calls  # only when the data is there

    days = read_calls(folder)
    split = {"train": [], "cal": [], "test": []}
    for d in sorted(days):
        month = int(d[2:4])
        split["train" if month <= 8 else "cal" if month <= 10 else "test"].append(d)
    arrays = {}
    for part, ds in split.items():
        xs, ys = zip(*(day_arrays(d, days[d]) for d in ds), strict=True)
        arrays[part] = (np.vstack(xs), np.concatenate(ys))
    scores, _ = compare(arrays["train"], arrays["cal"], arrays["test"], tolerance=1.0)
    return {"split": {k: {"days": len(v), "calls": len(arrays[k][1])} for k, v in split.items()},
            "mean_wait": round(float(arrays["test"][1].mean()), 2),
            "median_wait": round(float(np.median(arrays["test"][1])), 2),
            "share_answered_at_once": round(float(np.mean(arrays["test"][1] == 0)), 3),
            "tolerance_minutes": 1.0, "scores": scores}


def save_model(models: dict, test_scores: dict, low: float, high: float) -> None:
    import joblib
    import sklearn

    gq = models["gbm_quantile"]
    name = {(0.25, 0.75): "50", (0.1, 0.9): "80"}[(low, high)]
    (HERE / "models").mkdir(exist_ok=True)
    joblib.dump({"low": gq.models[low], "high": gq.models[high], "mid": gq.models[0.5]},
                HERE / "models" / "wait_gbm.joblib", compress=3)
    s = test_scores["gbm_quantile_conformal"]
    meta = {
        "feature_order": list(COLUMNS),
        "inputs": "the port's FEATURE_ORDER (8), then 3 derived by models.with_derived",
        "low_quantile": low, "high_quantile": high,
        "conformal_minutes": round(models["offsets"]["gbm_quantile"][name], 2),
        "scikit_learn": sklearn.__version__,
        "trained": date.today().isoformat(),
        "training_data": f"simulated, generator defaults, seeds {TRAIN_SEEDS.start}-{TRAIN_SEEDS.stop - 1}; "
                         f"calibration {CAL_SEEDS.start}-{CAL_SEEDS.stop - 1}",
        "test": {"days": len(TEST_SEEDS), "mae": s["mae"], "within_15": s["within_tol"],
                 f"cover_{name}": s[f"cover_{name}"], f"width_{name}": s[f"width_{name}"]},
    }
    (HERE / "models" / "wait_gbm.json").write_text(json.dumps(meta, indent=2) + "\n")


def table(scores: dict, tol_label: str = "15") -> str:
    head = (f"| Method | MAE | Within {tol_label} | Under | Under by >{tol_label} | Over by >{tol_label} | "
            "Pinball (25/50/75) | In 50% range | Width 50% | In 80% range | Width 80% |\n"
            "|---|---|---|---|---|---|---|---|---|---|---|\n")
    rows = []
    for name, r in scores.items():
        def g(k, r=r):
            return "n/a" if k not in r else f"{r[k]:.2f}" if k.startswith(("mae", "pinball", "width")) \
                else f"{r[k]:.3f}"
        rows.append(f"| {name} | {g('mae')} | {g('within_tol')} | {g('under')} | {g('under_by_tol')} | "
                    f"{g('over_by_tol')} | {g('pinball_25_50_75')} | {g('cover_50')} | {g('width_50')} | "
                    f"{g('cover_80')} | {g('width_80')} |")
    return head + "\n".join(rows)


def main(quick: bool = False) -> None:
    os.environ.setdefault("OMP_NUM_THREADS", "2")  # leave the rest of the machine alone
    tr, ca, te = (range(30), range(30, 40), range(40, 50)) if quick else (TRAIN_SEEDS, CAL_SEEDS, TEST_SEEDS)
    results: dict = {"seeds": {"train": [tr.start, tr.stop - 1], "cal": [ca.start, ca.stop - 1],
                               "test": [te.start, te.stop - 1]},
                     "calibration": {name: calibration_summary(cfg, range(100))
                                     for name, cfg in (("base", BASE), ("simple", SIMPLE))},
                     "scenarios": {}}
    for i, (name, cfg) in enumerate(SCENARIOS.items()):
        data = [to_arrays(make_examples(s, cfg)) for s in (tr, ca, te)]
        scores, models = compare(*data, linear=(i == 0))
        results["scenarios"][name] = {"test_patients": len(data[2][1]),
                                      "mean_wait": round(float(data[2][1].mean()), 1), "scores": scores}
        print(f"\n## {name} ({len(data[2][1])} test patients, mean wait {data[2][1].mean():.0f} min)\n")
        print(table(scores))
        if i == 0:
            base_models, base_scores = models, scores
            results["base_by_position"] = by_position_band(*data[2], models)
            results["conformal_minutes"] = models["offsets"]
    bank = os.environ.get("TWEN_BANK_DIR")
    if bank:
        results["bank"] = bank_check(Path(bank).expanduser())
        print("\n## Anonymous Bank call centre, 1999 (real, not health; tolerance 1 minute)\n")
        print(table(results["bank"]["scores"], "1"))
    elif (HERE / "results" / "results.json").exists():  # keep the last real-data numbers rather than lose them
        results["bank"] = json.loads((HERE / "results" / "results.json").read_text()).get("bank")
    if not quick:
        save_model(base_models, base_scores, 0.1, 0.9)
        (HERE / "results").mkdir(exist_ok=True)
        (HERE / "results" / "results.json").write_text(json.dumps(results, indent=2) + "\n")
    print(json.dumps(results["calibration"], indent=2))
    print(json.dumps(results["base_by_position"], indent=2))


if __name__ == "__main__":
    main(quick="--quick" in sys.argv)
