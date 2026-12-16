"""Self-checks for analyse.py. Run from the repo root:

    python -m unittest experiment/analysis/test_analyse.py

Needs the packages in requirements.txt, so it is not part of the root `tests/` suite that CI runs.
"""

import sys
import unittest
from pathlib import Path

import numpy as np
import pandas as pd
from scipy import stats

sys.path.insert(0, str(Path(__file__).resolve().parent))
import analyse as A  # noqa: E402

ROUNDS = sorted(d for d in (A.ROOT / "experiment").glob("results*") if (d / "summary.csv").exists())


class Reconcile(unittest.TestCase):
    """The numbers the analysis builds on agree with summary.csv and the raw files."""

    @classmethod
    def setUpClass(cls):
        cls.loaded = {d.name: A.load_round(d) for d in ROUNDS}

    def test_every_summary_row_found_its_folder(self):
        for name, (runs, _, _) in self.loaded.items():
            summary = pd.read_csv(A.ROOT / "experiment" / name / "summary.csv")
            self.assertEqual(len(runs), len(summary), name)
            self.assertFalse((runs.folder == "").any(), f"{name}: a run with no folder")

    def test_taps_reconcile_with_intended(self):
        for name, (runs, taps, _) in self.loaded.items():
            self.assertTrue((runs.taps_logged == runs.intended).all(), name)
            self.assertEqual(len(taps), runs.intended.sum(), name)

    def test_totals_match_summary(self):
        for name, (runs, _, holds) in self.loaded.items():
            summary = pd.read_csv(A.ROOT / "experiment" / name / "summary.csv")
            for col in ["intended", "conflicts_shown", "silent_diff_intent", "holds"]:
                self.assertEqual(runs[col].sum(), summary[col].sum(), f"{name} {col}")
            for col in ["lost", "duplicated"]:  # the oracle's own numbers; `lost`/`duplicated` drop walk-in false hits
                self.assertEqual(runs[f"{col}_oracle"].sum(), summary[col].sum(), f"{name} {col}")
            self.assertEqual(len(holds), summary.holds.sum(), f"{name} holds rows")

    def test_walk_in_correction_only_removes_walk_ins(self):
        for name, (runs, _, _) in self.loaded.items():
            full = runs[runs.ablation == "none"]
            w = full.walk_ins.fillna(0) if "walk_ins" in full else 0
            self.assertTrue(((full.lost_oracle - full.lost) <= w).all(), name)
            self.assertTrue((runs[runs.ablation != "none"].lost == runs[runs.ablation != "none"].lost_oracle).all(), name)

    def test_per_tap_error_never_exceeds_oracle_max(self):
        """Per tap uses a subset of the oracle's section 4 pairs, so its max can't be larger. Left out: A1 and A1+A2
        (no keys, so no oracle rows) and the online-only board O (its unsaved taps have no server time to match)."""
        for name, (runs, _, _) in self.loaded.items():
            r = runs[~runs.ablation.isin(["A1", "A1+A2", "O"])]
            self.assertTrue((r.server_err_max_s <= r.ts_max_abs_s + 0.01).all(), name)

    def test_bounds_table_counts(self):
        runs = pd.concat([r for r, _, _ in self.loaded.values()], ignore_index=True)
        b = A.bounds_table(runs)
        full = runs[runs.ablation == "none"]
        allrow = b[(b["round"] == "all rounds") & (b.outcome == "lost taps")].iloc[0]
        self.assertEqual(allrow.n, full.intended.sum())
        self.assertEqual(allrow.failures, full.lost.sum())


class Maths(unittest.TestCase):
    def test_zero_failure_bounds(self):
        for n in (10, 100, 15505):
            self.assertAlmostEqual(A.upper_one_sided(0, n), 1 - 0.05 ** (1 / n), places=9)
            self.assertAlmostEqual(A.cp_interval(0, n)[1], 1 - 0.025 ** (1 / n), places=9)
            self.assertEqual(A.cp_interval(0, n)[0], 0)
        self.assertAlmostEqual(A.upper_one_sided(0, 1000), 0.002991, places=5)  # about 3/n

    def test_wilcoxon_smallest_p(self):
        """10 pairs all one way: exact two-sided p = 2/2^10. 5 pairs: 2/2^5 = 0.0625 (why per-cell rows have no p)."""
        x = np.arange(1, 11, dtype=float)
        self.assertAlmostEqual(stats.wilcoxon(x + 1, x * 0, method="exact").pvalue, 2 / 2**10)
        self.assertAlmostEqual(stats.wilcoxon(x[:5] + 1, x[:5] * 0, method="exact").pvalue, 0.0625)

    def test_bursts(self):
        at = pd.date_range("2026-12-14 09:00", periods=7, freq="10s", tz="UTC")
        p = pd.DataFrame({"at_utc": at.astype(str), "ok": [1, 0, 0, 1, 0, 1, 1], "rtt_ms": 200.0,
                          "error": ["", "gaierror", "gaierror", "", "TimeoutError", "", ""]})
        p["at"] = at
        p["period"] = p["at"].map(A.period)
        b = A.bursts(p)
        self.assertEqual(list(b.failed_checks), [2, 1])
        self.assertEqual(list(b.duration_s), [20.0, 10.0])
        self.assertEqual(b.period.iloc[0], "working day (Mon-Fri 08-16)")

    def test_period(self):
        self.assertEqual(A.period(pd.Timestamp("2026-12-12 10:00", tz="UTC")),
                         "other (evening, early morning, weekend day)")  # Saturday
        self.assertEqual(A.period(pd.Timestamp("2026-12-15 23:00", tz="UTC")), "night (20-06)")


if __name__ == "__main__":
    unittest.main()
