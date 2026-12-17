"""Analysis of the offline board experiment (#13): tables, bounds, H1-H5 evidence, figures and RESULTS.md.

One command, from the repo root, after `pip install -r experiment/analysis/requirements.txt`:

    python experiment/analysis/analyse.py

It reads every experiment/results*/ folder that has a summary.csv (a new round, e.g. results-v3, is picked up
by itself) and every CSV in experiment/analysis/probe/, and rewrites experiment/analysis/out/ and RESULTS.md.
Options: --results DIR ... (only these folders), --probe CSV ... (other probe files), --out DIR.

Numbers only. No paper text: the team writes the paper.
"""

import argparse
import importlib.util
import json
from pathlib import Path

import matplotlib
import matplotlib.ticker

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from scipy import stats

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
# scripts/experiment.py splits oracle.txt into its numbered checks. Loaded by path: from the repo root the name
# `experiment` would find the experiment/ folder instead.
_spec = importlib.util.spec_from_file_location("experiment_script", ROOT / "scripts" / "experiment.py")
_mod = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_mod)
sections = _mod.sections

# Which ticket column the server stamps for each tap (same map as oracle-checks.sql, section 4).
STEP = {"arrived": "arrived_at", "call": "called_at", "seen": "closed_at", "no_show": "closed_at"}
FAULTS = ["cut", "lost-replies", "flapping", "measured"]
ALPHA = 0.05


# --- Small helpers ----------------------------------------------------------------------------------------

def rel(path) -> str:
    """Repo-relative path for the 'source' columns (never an absolute local path)."""
    return Path(path).resolve().relative_to(ROOT).as_posix()


def md(df: pd.DataFrame) -> str:
    """A DataFrame as a GitHub Markdown table (no tabulate dependency)."""
    cols = list(df.columns)
    out = ["| " + " | ".join(map(str, cols)) + " |", "|" + "---|" * len(cols)]
    for row in df.itertuples(index=False):
        out.append("| " + " | ".join("" if pd.isna(v) else str(v) for v in row) + " |")
    return "\n".join(out)


def save(df: pd.DataFrame, out: Path, name: str) -> pd.DataFrame:
    df.to_csv(out / f"{name}.csv", index=False)
    (out / f"{name}.md").write_text(md(df) + "\n")
    return df


def cp_interval(k: int, n: int, conf: float = 0.95) -> tuple[float, float]:
    """Two-sided Clopper-Pearson interval for k failures in n trials."""
    if n == 0:
        return np.nan, np.nan
    r = stats.binomtest(k, n).proportion_ci(confidence_level=conf, method="exact")
    return r.low, r.high


def upper_one_sided(k: int, n: int, conf: float = 0.95) -> float:
    """Exact one-sided upper bound (Clopper-Pearson). For k = 0 it is 1 - (1 - conf)^(1/n), about 3/n."""
    if n == 0:
        return np.nan
    return 1.0 if k == n else stats.beta.ppf(conf, k + 1, n - k)


def size_key(s):
    try:
        return int(s)
    except (TypeError, ValueError):
        return 10**9


def fault_key(f):
    return FAULTS.index(f) if f in FAULTS else len(FAULTS)


def order(df: pd.DataFrame, *extra) -> pd.DataFrame:
    keys = [c for c in ["round", "ablation", *extra, "fault", "size"] if c in df.columns]
    fn = {"fault": lambda s: s.map(fault_key), "size": lambda s: s.map(size_key),
          "ablation": lambda s: s.map(lambda a: "" if a == "none" else a)}
    return df.sort_values(keys, key=lambda s: fn.get(s.name, lambda x: x)(s)).reset_index(drop=True)


# --- Loading the runs -------------------------------------------------------------------------------------

def run_dir(round_dir: Path, ablation: str, run: str, batch: str = "") -> Path | None:
    """The folder of one outage pass. From round 3 on, summary.csv names it (`batch`). Before that: core/ for the
    full design, ablation-<A>/ for an ablation, else any match."""
    if batch and (round_dir / batch / run / "metrics.json").exists():
        return round_dir / batch / run
    want = "core" if ablation == "none" else f"ablation-{ablation}"
    hits = list(round_dir.glob(f"*/{run}/metrics.json"))
    exact = [h for h in hits if h.parent.parent.parent.name == want]
    pick = exact or (hits if len(hits) == 1 else [])
    return pick[0].parent if pick else None


def per_tap(d: Path, conflict_keys: set) -> pd.DataFrame:
    """Each tap's errors in seconds.

    server_err_s: the time the server stored for the step minus the harness's tap time (oracle section 4,
    but per tap). Only the last tap of an action on a ticket is used, because a later call or close overwrites
    the column, and taps the server refused (conflicts) are left out.
    board_err_s: the board's recorded occurredAt (board-outbox.csv) minus the harness's tap time (the
    harness's own 1 s check).
    """
    taps = pd.read_csv(d / "taps.csv")
    tickets = pd.read_csv(d / "tickets.csv").set_index("id")
    taps["tap_at"] = pd.to_datetime(taps.occurred_at, utc=True, format="ISO8601")
    box = d / "board-outbox.csv"
    if box.exists():
        b = pd.read_csv(box)
        b = b.assign(board_at=pd.to_datetime(b.occurred_at, utc=True, format="ISO8601"))
        taps = taps.merge(b[["key", "board_at"]].drop_duplicates("key"), on="key", how="left")
        taps["board_err_s"] = (taps.board_at - taps.tap_at).dt.total_seconds()
    else:
        taps["board_err_s"] = np.nan
    taps["server_err_s"] = np.nan
    last = ~taps.duplicated(["ticket_id", "action"], keep="last")
    use = last & taps.action.isin(list(STEP)) & ~taps.key.isin(conflict_keys) & taps.ticket_id.isin(tickets.index)
    for i in taps.index[use]:
        col = STEP[taps.at[i, "action"]]
        v = tickets.at[taps.at[i, "ticket_id"], col]
        if pd.notna(v):
            taps.at[i, "server_err_s"] = (pd.Timestamp(v) - taps.at[i, "tap_at"]).total_seconds()
    return taps[["key", "action", "ticket_id", "tap_at", "server_err_s", "board_err_s"]]


def load_round(round_dir: Path):
    """summary.csv plus what each run's own files add. Returns (runs, taps, holds)."""
    s = pd.read_csv(round_dir / "summary.csv", dtype={"size": str, "batch": str})
    s.insert(0, "round", round_dir.name)
    if "batch" not in s.columns:  # rounds 1 and 2: one folder per design
        s["batch"] = s.ablation.map(lambda a: "core" if a == "none" else f"ablation-{a}")
    # Which full-design runs an ablation is paired with: the same batch set-up (round 3 ran several).
    s["pair"] = s.batch.map(lambda b: {"addon/lrm-full": "lrm", "addon/lrm-A1": "lrm", "addon/lrm-A1A2": "lrm",
                                      "addon/a4-full": "a4", "addon/a4-A4": "a4"}.get(
        b, "core" if b == "core" or b.startswith("ablation-") else b))
    # Oracle checks 1 and 2 match taps to server events by key and action, and call a walk-in tap `walk_in`
    # where the server says `create`, so each walk-in shows as one lost and one duplicated tap (results-v3
    # README). The full-design rows are corrected here; the oracle's own numbers stay in *_oracle.
    s["lost_oracle"], s["duplicated_oracle"] = s.lost, s["duplicated"]
    if "walk_ins" in s.columns:
        w = s.walk_ins.fillna(0).astype(int).where(s.ablation == "none", 0)
        s["lost"], s["duplicated"] = (s.lost - w).clip(lower=0), (s["duplicated"] - w).clip(lower=0)
    runs, taps_all, holds_all = [], [], []
    for row in s.to_dict("records"):
        d = run_dir(round_dir, row["ablation"], row["run"], row["batch"])
        extra = {"folder": rel(d) if d else ""}
        if d is not None:
            m = json.loads((d / "metrics.json").read_text())
            start, end = (pd.Timestamp(m.get(k)) for k in ("outageStart", "outageEnd"))
            # Measured runs from round 3 count catch-up from the link coming back, so use the wait after the taps.
            empty = end + pd.Timedelta(milliseconds=m.get("waitedAfterTapsMs", m.get("catchUpMs", 0)))
            o = sections((d / "oracle.txt").read_text()) if (d / "oracle.txt").exists() else {}
            conflict_keys = {r["key"] for r in o.get("3", [])}
            t = per_tap(d, conflict_keys)
            extra |= {"actions_in_outage": m.get("actionsInOutage"), "planned": m.get("planned"),
                      # Measured runs from round 3: did the replayed trace take the link down at all?
                      "link_went_down": (m["linkUpAt"] is not None) if "traceStartRow" in m else np.nan,
                      "outage_s": round((end - start).total_seconds(), 2),
                      "taps_logged": len(t), "tickets_touched": t.ticket_id.nunique(),
                      "server_err_max_s": round(t.server_err_s.abs().max(), 3),
                      "board_err_max_s": round(t.board_err_s.abs().max(), 3)}
            taps_all.append(t.assign(round=round_dir.name, batch=row["batch"], ablation=row["ablation"], run=row["run"],
                                     fault=row["fault"], size=row["size"]))
            for h in o.get("5", []):
                held = pd.Timestamp(h["held_at"])
                resumed = pd.Timestamp(h["resumed_at"]) if h["resumed_at"] else pd.NaT
                holds_all.append({"round": round_dir.name, "batch": row["batch"], "ablation": row["ablation"], "run": row["run"],
                                  "fault": row["fault"], "size": row["size"], "reason": h["reason"],
                                  "held_at": held, "resumed_at": resumed,
                                  "hold_s": (resumed - held).total_seconds() if pd.notna(resumed) else np.nan,
                                  "held_after_outage_start_s": (held - start).total_seconds(),
                                  "held_minus_outbox_empty_s": (held - empty).total_seconds(),
                                  "resumed_minus_outbox_empty_s": (resumed - empty).total_seconds()
                                  if pd.notna(resumed) else np.nan,
                                  "folder": rel(d)})
        runs.append(row | extra)
    taps = pd.concat(taps_all, ignore_index=True) if taps_all else pd.DataFrame()
    return pd.DataFrame(runs), taps, pd.DataFrame(holds_all)


# --- Tables -----------------------------------------------------------------------------------------------

def cell_table(runs: pd.DataFrame) -> pd.DataFrame:
    g = runs.groupby(["round", "batch", "ablation", "fault", "size"], sort=False)
    t = g.agg(runs=("run", "count"), taps=("intended", "sum"), skipped=("skipped", "sum"),
              taps_in_outage=("actions_in_outage", "sum"), outage_s_median=("outage_s", "median"),
              lost=("lost", "sum"), duplicated=("duplicated", "sum"), dup_by_intent=("duplicated_by_intent", "sum"),
              conflicts_expected=("conflicts_expected_409", "sum"), conflicts_shown=("conflicts_shown", "sum"),
              patient_cancels=("patient_cancels", "sum"), silent_diff_intent=("silent_diff_intent", "sum"),
              silent_diff_vs_ref=("silent_diff_vs_ref", "sum"), ref_taps_differ=("ref_taps_differ", "sum"),
              ts_max_abs_s=("ts_max_abs_s", "max"), catch_up_median_s=("catch_up_s", "median"),
              catch_up_max_s=("catch_up_s", "max"), holds=("holds", "sum"), holds_open_at_end=("hold_open_at_end", "sum"),
              board_mismatches=("board_mismatches", "sum")).reset_index()
    return order(t.round(2))


def bounds_table(runs: pd.DataFrame) -> pd.DataFrame:
    """Failures per trial with exact intervals: per round x fault (full design), per round, and all rounds."""
    full = runs[runs.ablation == "none"]
    groups = [(r, f, x) for (r, f), x in full.groupby(["round", "fault"], sort=False)]
    groups += [(r, "all faults", x) for r, x in full.groupby("round", sort=False)]
    groups += [("all rounds", "all faults", full)]
    rows = []
    for rnd, fault, x in groups:
        for outcome, k, n, unit in [
            ("lost taps", x.lost.sum(), x.intended.sum(), "taps"),
            ("duplicated taps", x["duplicated"].sum(), x.intended.sum(), "taps"),
            ("silent differences (vs intent)", x.silent_diff_intent.sum(), x.tickets_touched.sum(), "tickets touched"),
            ("conflicts not shown", (x.conflicts_expected_409 - x.conflicts_shown).clip(lower=0).sum(),
             x.conflicts_expected_409.sum(), "expected conflicts"),
        ]:
            k, n = int(k), int(n)
            lo, hi = cp_interval(k, n)
            rows.append({"round": rnd, "fault": fault, "outcome": outcome, "failures": k, "n": n, "unit": unit,
                         "rate": round(k / n, 6) if n else np.nan,
                         "cp95_low": round(lo, 6), "cp95_high": round(hi, 6),
                         "upper95_one_sided": round(upper_one_sided(k, n), 6),
                         "rule_of_three": round(3 / n, 6) if n >= 30 and k == 0 else np.nan})  # 3/n only holds for large n
    return pd.DataFrame(rows)


def online_only_table(runs: pd.DataFrame) -> pd.DataFrame:
    """The plan's 'before' number, counted from the scripts: every tap inside the outage window would be refused
    by a board with no offline mode. For flapping this over-counts (the link is up half the window)."""
    full = runs[runs.ablation == "none"]
    t = full.groupby(["round", "fault", "size"], sort=False).agg(
        runs=("run", "count"), taps_in_outage=("actions_in_outage", "sum"),
        offline_board_lost=("lost", "sum"), offline_board_conflicts_shown=("conflicts_shown", "sum")).reset_index()
    t.insert(4, "online_only_refused", t.taps_in_outage)
    return order(t)


def online_only_board_table(runs: pd.DataFrame) -> pd.DataFrame:
    """The online-only board itself (ablation O, round 3): what happened to taps in the outage. `listed_not_saved`
    = conflicts_shown (the board's "Not saved: no connection" list). For lost replies the server saved the tap
    although the board listed it, so `lost` is 0 there (results-v3 README)."""
    o = runs[runs.ablation == "O"]
    if o.empty:
        return pd.DataFrame()
    t = o.groupby(["round", "fault", "size"], sort=False).agg(
        runs=("run", "count"), taps=("intended", "sum"), taps_in_outage=("actions_in_outage", "sum"),
        lost=("lost", "sum"), listed_not_saved=("conflicts_shown", "sum"),
        silent_diff_intent=("silent_diff_intent", "sum")).reset_index()
    return order(t)


def ablation_table(runs: pd.DataFrame, taps: pd.DataFrame) -> pd.DataFrame:
    """Each ablation against the full design, paired by cell and seed (same cell, same run number).

    Test: exact Wilcoxon signed-rank, two-sided, on the paired differences, pooled over the ablation's cells.
    With 5 pairs in one cell the smallest possible two-sided p is 0.0625, so the per-cell rows report only
    the direction; the pooled row (10 pairs) can reach p = 0.002. Pairs with no difference are dropped (the
    'wilcox' zero method); when every pair is equal there is nothing to test.
    """
    metrics = {"duplicated_by_intent": "duplicated_by_intent", "silent_diff_intent": "silent_diff_intent",
               "silent_diff_vs_ref": "silent_diff_vs_ref", "conflicts_shown": "conflicts_shown",
               "server_err_max_s": "server_err_max_s", "catch_up_s": "catch_up_s", "holds": "holds",
               # Round 3 dry worker: 2 s ticks in the outage with a "come now" text due and not held (A4).
               "dw_ticks_due_unheld_outage": "dw_ticks_due_unheld_outage"}
    full = runs[runs.ablation == "none"]
    rows = []
    for (rnd, abl), a in runs[runs.ablation != "none"].groupby(["round", "ablation"], sort=False):
        pairs = a.merge(full[full["round"] == rnd], on=["round", "pair", "cell", "run"], suffixes=("_abl", "_full"))
        if pairs.empty:
            continue
        for name, col in metrics.items():
            if f"{col}_abl" not in pairs or pairs[f"{col}_abl"].isna().all():
                continue
            for scope, p in [*pairs.groupby("cell", sort=False), ("pooled", pairs)]:
                x, y = p[f"{col}_abl"].astype(float), p[f"{col}_full"].astype(float)
                diff = (x - y).to_numpy()
                nz = diff[diff != 0]
                if scope == "pooled" and len(nz) > 0:
                    res = stats.wilcoxon(x, y, zero_method="wilcox", method="exact")
                    pval = round(float(res.pvalue), 4)
                else:
                    pval = np.nan
                rows.append({"round": rnd, "ablation": abl, "metric": name, "cells": scope, "pairs": len(p),
                             "ablation_mean": round(x.mean(), 3), "full_mean": round(y.mean(), 3),
                             "ablation_max": round(x.max(), 3), "full_max": round(y.max(), 3),
                             "pairs_ablation_higher": int((diff > 0).sum()), "pairs_equal": int((diff == 0).sum()),
                             "pairs_ablation_lower": int((diff < 0).sum()),
                             "wilcoxon_exact_p": pval})
    return pd.DataFrame(rows)


def percentiles(s: pd.Series, ps=(50, 90, 95, 99)) -> dict:
    s = s.dropna()
    return {"n": len(s), **{f"p{p}": round(float(np.percentile(s, p)), 3) if len(s) else np.nan for p in ps},
            "max": round(float(s.max()), 3) if len(s) else np.nan}


def tap_error_table(taps: pd.DataFrame) -> pd.DataFrame:
    rows = []
    for (rnd, abl), x in taps.groupby(["round", "ablation"], sort=False):
        for col in ["server_err_s", "board_err_s"]:
            rows.append({"round": rnd, "ablation": abl, "error": col, **percentiles(x[col].abs()),
                         "over_1s": int((x[col].abs() > 1).sum())})
    return order(pd.DataFrame(rows))


def catch_up_table(runs: pd.DataFrame) -> pd.DataFrame:
    rows = []
    for (rnd, batch, cell), x in runs[runs.ablation == "none"].groupby(["round", "batch", "cell"], sort=False):
        c = x.catch_up_s
        rows.append({"round": rnd, "batch": batch, "cell": cell, "fault": x.fault.iloc[0], "size": x["size"].iloc[0],
                     "runs": len(c), "min": c.min(),
                     "median": c.median(), "max": c.max(), "within_60s": int((c <= 60).sum()),
                     "outage_s_median": x.outage_s.median()})
    return order(pd.DataFrame(rows))


# --- Hypotheses -------------------------------------------------------------------------------------------

def hypotheses(runs, bounds, abl, holds) -> pd.DataFrame:
    full = runs[runs.ablation == "none"]
    allb = bounds[(bounds["round"] == "all rounds")].set_index("outcome")
    rows = []

    lost, dup, n = int(full.lost.sum()), int(full["duplicated"].sum()), int(full.intended.sum())
    rows.append({"h": "H1", "verdict": "supported" if lost == dup == 0 else "not supported",
                 "evidence": f"{lost} lost and {dup} duplicated in {n} taps, full design, all rounds and faults; "
                             f"one-sided 95% upper bound {allb.at['lost taps', 'upper95_one_sided']:.2e} per tap "
                             f"(rule of three {3 / n:.2e})",
                 "source": "out/bounds.csv; summary.csv lost, duplicated, intended"})

    silent, touched = int(full.silent_diff_intent.sum()), int(full.tickets_touched.sum())
    miss = int((full.conflicts_expected_409 - full.conflicts_shown).abs().sum())
    vs_ref = int(full.silent_diff_vs_ref.sum())
    rows.append({"h": "H2", "verdict": "supported (on silent_diff_intent); see caveat on silent_diff_vs_ref"
                 if silent == 0 and miss == 0 else "not supported",
                 "evidence": f"silent_diff_intent {silent} of {touched} tickets touched (upper bound "
                             f"{allb.at['silent differences (vs intent)', 'upper95_one_sided']:.2e}); conflicts "
                             f"expected vs shown differ by {miss} in total over {int(full.conflicts_expected_409.sum())}; "
                             f"silent_diff_vs_ref total {vs_ref} (by round: "
                             + ", ".join(f"{r} {int(x.silent_diff_vs_ref.sum())}" for r, x in full.groupby("round"))
                             + ")",
                 "source": "out/bounds.csv; summary.csv silent_diff_intent, silent_diff_vs_ref, conflicts_*"})

    parts, n_ok = [], 0
    pooled = abl[abl.cells == "pooled"] if len(abl) else abl
    for a in sorted(runs.ablation.unique()):
        if a in ("none", "O"):  # O is the online-only board, not an ablation of one rule
            continue
        x = pooled[pooled.ablation == a]
        worse = x[(x.pairs_ablation_higher > 0) & (x.pairs_ablation_lower == 0)
                  & ~x.metric.isin(["catch_up_s"])]
        sig = worse[worse.wilcoxon_exact_p < ALPHA]
        if len(sig):
            n_ok += 1
        parts.append(f"{a}: " + ("; ".join(f"{r.metric} higher in {r.pairs_ablation_higher}/{r.pairs} pairs "
                                           f"({r['round']}, p={r.wilcoxon_exact_p})" for _, r in sig.iterrows())
                                 or "no failure the full design does not also show"))
    n_abl = len([a for a in runs.ablation.unique() if a not in ("none", "O")])
    rows.append({"h": "H3", "verdict": "supported" if n_ok == n_abl and n_abl else
                 f"not supported as stated ({n_ok} of {n_abl} ablations show a failure)",
                 "evidence": " | ".join(parts), "source": "out/ablations.csv"})

    allm = full[(full.fault == "measured") & (full["size"] == "100")]
    # Only runs where the replayed trace took the link down are an outage (round 1's night samples never did).
    m = allm[allm.link_went_down == True]  # noqa: E712 (NaN for older rounds)
    if len(allm):
        k = int((m.catch_up_s <= 60).sum())
        lo, _ = cp_interval(k, len(m))
        rows.append({"h": "H4", "verdict": "not tested: no measured run had an outage (delay only)" if not len(m)
                     else ("supported" if k / len(m) >= 0.95 else "not supported"),
                     "evidence": f"measured, size 100, link went down: {k}/{len(m)} runs empty within 60 s of the "
                                 f"link coming back (CP 95% lower {lo:.2f}); all measured-100 runs by cell: "
                                 + "; ".join(f"{c} ({r}): {int((x.catch_up_s <= 60).sum())}/{len(x)} within 60 s, "
                                             f"median {x.catch_up_s.median()} s, max {x.catch_up_s.max()} s"
                                             + (f", link went down in {int((x.link_went_down == True).sum())}"  # noqa: E712
                                                if x.link_went_down.notna().any() else ", no failed slot (delay only)")
                                             for (r, c), x in allm.groupby(["round", "cell"])),
                     "source": "out/catch_up.csv; summary.csv catch_up_s"})
    else:
        rows.append({"h": "H4", "verdict": "not tested yet (no measured-100 runs)", "evidence": "", "source": ""})
    c100 = full[full["size"] == "100"]
    rows[-1]["evidence"] += (f" | other faults, size 100: {int((c100.catch_up_s <= 60).sum())}/{len(c100)} "
                             f"runs within 60 s, max {c100.catch_up_s.max()} s")

    h = holds[holds.ablation == "none"] if len(holds) else holds
    if len(h):
        closed = h.dropna(subset=["resumed_at"])
        late = int((closed.resumed_minus_outbox_empty_s > 30).sum())
        rows.append({"h": "H5", "verdict": "partly tested: texts sent during a hold cannot be counted (no SMS worker); "
                     + ("every closed hold ended within 30 s of the outbox emptying" if late == 0 else
                        f"{late} closed holds ended over 30 s after the outbox emptied"),
                     "evidence": f"{len(h)} holds ({', '.join(f'{k} {v}' for k, v in h.reason.value_counts().items())}); "
                                 f"{len(closed)} closed, {len(h) - len(closed)} still open at export; closed holds "
                                 f"ended at {closed.resumed_minus_outbox_empty_s.min():+.2f} to "
                                 f"{closed.resumed_minus_outbox_empty_s.max():+.2f} s from the outbox emptying "
                                 f"(minus = before); open holds started at "
                                 f"{h[h.resumed_at.isna()].held_minus_outbox_empty_s.min():+.2f} to "
                                 f"{h[h.resumed_at.isna()].held_minus_outbox_empty_s.max():+.2f} s from it; "
                                 f"longest closed hold {closed.hold_s.max():.1f} s",
                     "source": "out/holds.csv; oracle.txt section 5; metrics.json"})
    else:
        rows.append({"h": "H5", "verdict": "not tested (no holds)", "evidence": "", "source": ""})
    return pd.DataFrame(rows)


# --- Network probe ----------------------------------------------------------------------------------------

def period(ts: pd.Timestamp) -> str:
    """Accra is on GMT all year, so UTC is local time."""
    if ts.weekday() < 5 and 8 <= ts.hour < 16:
        return "working day (Mon-Fri 08-16)"
    if ts.hour >= 20 or ts.hour < 6:
        return "night (20-06)"
    return "other (evening, early morning, weekend day)"


def load_probe(files) -> pd.DataFrame:
    frames = [pd.read_csv(f).assign(file=Path(f).name) for f in files]
    p = pd.concat(frames, ignore_index=True)
    p["at"] = pd.to_datetime(p.at_utc, utc=True)
    p = p.sort_values("at").drop_duplicates("at").reset_index(drop=True)
    p["ok"] = p.ok.astype(int)
    p["period"] = p["at"].map(period)
    return p


def bursts(p: pd.DataFrame) -> pd.DataFrame:
    """Runs of consecutive failed checks. Duration: first failed check to the next successful one (failed checks
    can take up to the probe's 10 s timeout, so this is wider than checks x 10 s)."""
    run_id = (p.ok != p.ok.shift()).cumsum()
    rows = []
    for _, x in p[p.ok == 0].groupby(run_id[p.ok == 0]):
        after = p[p["at"] > x["at"].iloc[-1]]
        end = after["at"].iloc[0] if len(after) else x["at"].iloc[-1]
        rows.append({"start": x["at"].iloc[0], "end": end, "failed_checks": len(x),
                     "duration_s": (end - x["at"].iloc[0]).total_seconds(),
                     "errors": ";".join(sorted(x.error.dropna().astype(str).unique())),
                     "period": x["period"].iloc[0]})
    return pd.DataFrame(rows, columns=["start", "end", "failed_checks", "duration_s", "errors", "period"])


def probe_tables(p: pd.DataFrame, b: pd.DataFrame, out: Path) -> dict:
    ok = p[p.ok == 1]
    t = {}
    rows = []
    for name, x in [*p.groupby("period"), ("all", p)]:
        bb = b[b.period == name] if name != "all" else b
        hours = len(x) * 10 / 3600
        rows.append({"period": name, "checks": len(x), "hours_covered": round(hours, 1),
                     "success_rate": round(x.ok.mean(), 5), "failed": int((x.ok == 0).sum()),
                     "bursts": len(bb), "bursts_30s_plus": int((bb.duration_s >= 30).sum()),
                     "bursts_per_10h": round(len(bb) / hours * 10, 2) if hours else np.nan,
                     "longest_burst_s": bb.duration_s.max() if len(bb) else 0,
                     **{f"rtt_{k}": v for k, v in percentiles(x[x.ok == 1].rtt_ms).items() if k != "n"}})
    t["by_period"] = save(pd.DataFrame(rows), out, "probe_by_period")
    hr = []
    for h, x in p.groupby(p["at"].dt.hour):
        hr.append({"hour_utc": h, "checks": len(x), "success_rate": round(x.ok.mean(), 4),
                   **{f"rtt_{k}": v for k, v in percentiles(x[x.ok == 1].rtt_ms).items() if k != "n"}})
    t["by_hour"] = save(pd.DataFrame(hr), out, "probe_by_hour")
    day = []
    for d, x in p.groupby(p["at"].dt.date):
        bb = b[b.start.dt.date == d]
        day.append({"date": str(d), "weekday": pd.Timestamp(d).day_name(), "first": x["at"].min().strftime("%H:%M"),
                    "last": x["at"].max().strftime("%H:%M"), "checks": len(x), "success_rate": round(x.ok.mean(), 4),
                    "bursts": len(bb), "bursts_30s_plus": int((bb.duration_s >= 30).sum()),
                    "failed_checks": int((x.ok == 0).sum()), "longest_burst_s": bb.duration_s.max() if len(bb) else 0})
    t["by_day"] = save(pd.DataFrame(day), out, "probe_by_day")
    fl = []
    for f, x in p.groupby("file", sort=True):
        bb = b[(b.start >= x["at"].min()) & (b.start <= x["at"].max())]
        lens = bb.failed_checks.value_counts().sort_index()
        fl.append({"file": f, "first": x["at"].min().strftime("%Y-%m-%d %H:%M"),
                   "last": x["at"].max().strftime("%Y-%m-%d %H:%M"), "checks": len(x),
                   "failed": int((x.ok == 0).sum()), "answered_share": round(x.ok.mean(), 4),
                   "rtt_median_ms": round(float(x[x.ok == 1].rtt_ms.median()), 1),
                   "failure_runs": len(bb),
                   "longest_run_checks": int(bb.failed_checks.max()) if len(bb) else 0,
                   "longest_run_s": bb.duration_s.max() if len(bb) else 0,
                   "run_lengths_checks": "; ".join(f"{k}: {v}" for k, v in lens.items())})
    t["by_file"] = save(pd.DataFrame(fl), out, "probe_by_file")
    bo = b.assign(start=b.start.dt.strftime("%Y-%m-%d %H:%M:%S"), end=b.end.dt.strftime("%Y-%m-%d %H:%M:%S"))
    t["bursts"] = save(bo, out, "probe_bursts")
    t["gaps"] = int((p["at"].diff().dt.total_seconds() > 30).sum())
    t["rtt_all"] = percentiles(ok.rtt_ms)
    t["span"] = (p["at"].min(), p["at"].max())
    t["errors"] = p[p.ok == 0].error.value_counts().to_dict()
    return t


# --- Figures (ACM single column: 3.33 in wide, 8 pt, greyscale-safe) -------------------------------------

plt.rcParams.update({"font.size": 8, "axes.titlesize": 8, "axes.labelsize": 8, "legend.fontsize": 7,
                     "xtick.labelsize": 7, "ytick.labelsize": 7, "axes.spines.top": False,
                     "axes.spines.right": False, "savefig.dpi": 300, "font.family": "DejaVu Sans",
                     "svg.fonttype": "none", "svg.hashsalt": "twen"})
GREYS = ["#000000", "#555555", "#999999", "#cccccc"]
# One look per fault, the same in every figure: (marker, edge colour, filled?)
FAULT_STYLE = {"cut": ("o", "#000000", True), "lost-replies": ("s", "#555555", False),
               "flapping": ("^", "#999999", True), "measured": ("D", "#000000", False)}


def figsave(fig, out: Path, name: str):
    fig.tight_layout(pad=0.3)
    for ext in ("png", "svg"):
        fig.savefig(out / f"{name}.{ext}", bbox_inches="tight", metadata={"Date": None} if ext == "svg" else None)
    plt.close(fig)


ROUND_NAMES = {"results": "Round 1", "results-v2": "Round 2", "results-v3": "Round 3",
               "results-measured": "Measured MTN trace"}  # also the panel order
FAULT_NAMES = {"cut": "cut", "lost-replies": "lost replies", "flapping": "flapping", "measured": "measured MTN trace",
               "lost-replies-many": "lost replies (many)"}


def fig_catch_up(runs, out):
    """One panel per round, full page width (ACM figure*), so titles and ticks don't collide."""
    full = runs[runs.ablation == "none"]
    rounds = sorted(full["round"].unique(), key=lambda r: list(ROUND_NAMES).index(r) if r in ROUND_NAMES else 99)
    fig, axes = plt.subplots(1, len(rounds), figsize=(7.0, 2.2), sharey=True, squeeze=False)
    for ax, rnd in zip(axes[0], rounds):
        x = full[full["round"] == rnd]
        faults = [f for f in sorted(x.fault.unique(), key=fault_key)]
        sizes = sorted(x["size"].unique(), key=size_key)
        w = 0.8 / len(faults)
        for i, f in enumerate(faults):
            mk, c, filled = FAULT_STYLE.get(f, ("x", "#000000", True))
            for j, s in enumerate(sizes):
                v = x[(x.fault == f) & (x["size"] == s)].catch_up_s
                xs = np.full(len(v), j + (i - (len(faults) - 1) / 2) * w)
                ax.scatter(xs, v, s=12, marker=mk, facecolor=c if filled else "white", edgecolor=c,
                           linewidth=0.7, label=FAULT_NAMES.get(f, f) if j == 0 else None, zorder=3)
        ax.axhline(60, color="#777777", lw=0.6, ls="--")
        ax.set_xticks(range(len(sizes)), sizes)
        ax.set_xlim(-0.6, len(sizes) - 0.4)
        ax.set_title(ROUND_NAMES.get(rnd, rnd))
    axes[0][0].set_ylabel("Catch-up time (s)")
    axes[0][0].text(-0.5, 61.5, "H4 limit, 60 s", fontsize=7, va="bottom", color="#555555")
    fig.supxlabel("Outage size (staff actions)", fontsize=8, y=0.1)
    handles = {}
    for ax in axes[0]:
        for h in ax.collections:
            if not h.get_label().startswith("_"):
                handles.setdefault(h.get_label(), h)
    fig.legend(handles.values(), handles.keys(), frameon=False, loc="lower center", ncol=len(handles),
               bbox_to_anchor=(0.5, -0.06), handletextpad=0.3, columnspacing=1.2)
    fig.tight_layout(pad=0.3, rect=(0, 0.08, 1, 1))
    for ext in ("png", "svg"):
        fig.savefig(out / f"fig1-catch-up.{ext}", bbox_inches="tight", metadata={"Date": None} if ext == "svg" else None)
    plt.close(fig)


def fig_tap_error(taps, out):
    """ECDF of the per-tap error the server stored, full design vs each ablation, round 2."""
    # Round 2: the round with every single-rule ablation (A1 to A4) on the same cells; round 3 changed the set.
    rnd = "results-v2" if "results-v2" in set(taps["round"]) else sorted(taps["round"].unique())[-1]
    x = taps[taps["round"] == rnd]
    fig, ax = plt.subplots(figsize=(3.33, 2.3))
    styles = {"none": ("-", GREYS[0]), "A1": ((0, (1, 1)), GREYS[2]), "A2": ("--", GREYS[1]), "A3": ("-.", GREYS[0]),
              "A4": ((0, (3, 1, 1, 1, 1, 1)), GREYS[1])}
    for abl in sorted(x.ablation.unique(), key=lambda a: "" if a == "none" else a):
        e = np.sort(x[x.ablation == abl].server_err_s.abs().dropna().clip(lower=1e-3))
        if len(e) == 0:
            continue
        ls, c = styles.get(abl, ("-", GREYS[2]))
        lab = "full design" if abl == "none" else abl
        ax.step(e, np.arange(1, len(e) + 1) / len(e), where="post", ls=ls, color=c, lw=1.2, label=f"{lab} (n={len(e)})")
    ax.set_xscale("log")
    ax.set_xlabel("|Stored step time - tap time| (s, log scale)")
    ax.set_ylabel("Fraction of taps")
    ax.set_title(f"Stored time error per tap, {ROUND_NAMES.get(rnd, rnd)}")
    ax.legend(frameon=False, loc="upper center", bbox_to_anchor=(0.5, -0.28), ncol=3, columnspacing=0.8,
              handlelength=2.2)
    figsave(fig, out, "fig2-tap-time-error")


def fig_bounds(bounds, out):
    """Observed failures (all 0 so far) with the exact one-sided 95% upper bound, per fault, full design."""
    b = bounds[(bounds["round"] == "all rounds")]
    per_fault = []
    full_rounds = bounds[(bounds["round"] != "all rounds") & (bounds.fault != "all faults")]
    for (fault, outcome), x in full_rounds.groupby(["fault", "outcome"]):
        k, n = int(x.failures.sum()), int(x.n.sum())
        per_fault.append({"fault": fault, "outcome": outcome, "k": k, "n": n, "ub": upper_one_sided(k, n)})
    for _, r in b.iterrows():
        per_fault.append({"fault": "all faults", "outcome": r.outcome, "k": r.failures, "n": r.n,
                          "ub": r.upper95_one_sided})
    d = pd.DataFrame(per_fault)
    d = d[d.outcome.isin(["lost taps", "silent differences (vs intent)"])]
    labels = [f for f in sorted(d.fault.unique(), key=lambda f: fault_key(f) if f != "all faults" else 99)]
    fig, ax = plt.subplots(figsize=(3.33, 1.9))
    for i, (outcome, mk) in enumerate([("lost taps", "o"), ("silent differences (vs intent)", "s")]):
        y = np.arange(len(labels)) + (i - 0.5) * 0.3
        x = d[d.outcome == outcome].set_index("fault").reindex(labels)
        ax.hlines(y, 0, x.ub * 100, color=GREYS[i], lw=1.2)
        ax.scatter(x.k / x.n * 100, y, marker=mk, s=12, facecolor=GREYS[i] if i == 0 else "white",
                   edgecolor=GREYS[i], zorder=3, label=f"{outcome}")
        for yy, (_, r) in zip(y, x.iterrows()):
            ax.text(r.ub * 100, yy, f" {int(r.k)}/{int(r.n)}", va="center", fontsize=6)
    ax.set_yticks(range(len(labels)), labels)
    ax.invert_yaxis()
    ax.set_xlabel("Failure rate, observed and 95% upper bound (%)")
    ax.set_xlim(0, d.ub.max() * 100 * 1.45)
    ax.legend(frameon=False, loc="lower right", fontsize=6)
    figsave(fig, out, "fig3-failure-bounds")


def fig_probe_hour(p, out):
    fig, (a1, a2) = plt.subplots(2, 1, figsize=(3.33, 2.8), sharex=True, gridspec_kw={"height_ratios": [1, 1.6]})
    g = p.groupby(p["at"].dt.hour)
    fail = 100 * (1 - g.ok.mean())
    a1.bar(fail.index, fail.values, color=GREYS[1], width=0.8)
    a1.set_ylabel("Failed checks (%)")
    ok = p[p.ok == 1]
    q = ok.groupby(ok["at"].dt.hour).rtt_ms.quantile([0.5, 0.9, 0.99]).unstack()
    for (col, ls, c, lab) in [(0.5, "-", GREYS[0], "median"), (0.9, "--", GREYS[1], "90th pct"),
                              (0.99, ":", GREYS[0], "99th pct")]:
        a2.plot(q.index, q[col], ls=ls, color=c, lw=1, marker="o", ms=2, label=lab)
    a2.set_yscale("log")
    a2.set_ylim(100, 20000)
    a2.yaxis.set_major_formatter(matplotlib.ticker.FuncFormatter(lambda v, _: f"{v:g}"))
    a2.yaxis.set_minor_formatter(matplotlib.ticker.NullFormatter())
    a2.set_ylabel("Round trip (ms, log)")
    a2.set_xlabel("Hour of day (GMT = Accra time)")
    a2.set_xticks(range(0, 24, 3))
    a2.legend(frameon=False, ncol=3, loc="upper left", fontsize=6)
    for a in (a1, a2):
        a.axvspan(8, 16, color="#eeeeee", zorder=0, lw=0)
    a1.text(12, a1.get_ylim()[1] * 0.92, "08-16", ha="center", va="top", fontsize=6, color="#555555")
    figsave(fig, out, "fig4-network-by-hour")


def fig_probe_timeline(p, b, out):
    days = sorted(p["at"].dt.date.unique())
    fig, ax = plt.subplots(figsize=(3.33, 0.35 + 0.32 * len(days)))
    for i, d in enumerate(days):
        x = p[p["at"].dt.date == d]
        h = x["at"].dt.hour + x["at"].dt.minute / 60 + x["at"].dt.second / 3600
        ax.hlines(i, h.min(), h.max(), color="#bbbbbb", lw=3)
        bb = b[b.start.dt.date == d]
        for _, r in bb.iterrows():
            s = r.start.hour + r.start.minute / 60 + r.start.second / 3600
            ax.hlines(i, s, s + max(r.duration_s, 60) / 3600, color="black", lw=6)
    ax.set_yticks(range(len(days)), [pd.Timestamp(d).strftime("%a %d %b") for d in days])
    ax.invert_yaxis()
    ax.set_xlim(0, 24)
    ax.set_xticks(range(0, 25, 3))
    ax.set_xlabel("Hour of day (GMT). Grey: probe running; black: failed checks")
    ax.axvspan(8, 16, color="#f2f2f2", zorder=0, lw=0)
    ax.spines["left"].set_visible(False)
    ax.tick_params(axis="y", length=0)
    figsave(fig, out, "fig5-network-timeline")


# --- RESULTS.md -------------------------------------------------------------------------------------------

def results_md(runs, cells, bounds, abl, hyp, catch, tap_err, holds, online, net, out: Path,
               online_board: pd.DataFrame | None = None) -> str:
    full = runs[runs.ablation == "none"]
    bad_runs = int(((full.lost + full["duplicated"] + full.silent_diff_intent
                     + (full.conflicts_expected_409 - full.conflicts_shown).abs()) > 0).sum())
    o = rel(out)
    L = ["# Offline board experiment: numbers for the paper (#13)", "",
         f"Generated by `experiment/analysis/analyse.py` from {', '.join(f'`{r}`' for r in sorted(runs['round'].unique()))}"
         " and the probe CSVs in `experiment/analysis/probe/`. Do not edit by hand: rerun the script. The "
         "threats and caveats section comes from `CAVEATS.md`, which is edited by hand.", "",
         "Notes and tables only. Every number has its source: a file and column. `out/` is "
         f"`{o}/`. The paper text is the team's to write.", "",
         "## Where things are", "",
         "| What | File |", "|---|---|",
         f"| Every outage pass, with the derived columns below | `{o}/runs.csv` |",
         f"| Per round x ablation x fault x size | `{o}/cells.csv`, `.md` |",
         f"| Zero-failure bounds (Clopper-Pearson) | `{o}/bounds.csv`, `.md` |",
         f"| Ablation vs full design, paired | `{o}/ablations.csv`, `.md` |",
         f"| H1-H5 | `{o}/hypotheses.csv`, `.md` |",
         f"| Catch-up time per cell | `{o}/catch_up.csv`, `.md` |",
         f"| Tap-time error percentiles | `{o}/tap_error.csv`, `.md` |",
         f"| Text holds, one row each | `{o}/holds.csv`, `.md` |",
         f"| Online-only comparison | `{o}/online_only.csv`, `.md` (counted from the scripts); "
         f"`{o}/online_only_board.csv`, `.md` (the online-only board, round 3) |",
         f"| Network probe | `{o}/probe_by_file`, `probe_by_period`, `probe_by_hour`, `probe_by_day`, `probe_bursts` (`.csv`, `.md`) |",
         f"| Figures | `{o}/fig*.png` and `.svg` |", "",
         "Derived columns in `runs.csv` (not in `summary.csv`): `actions_in_outage`, `outage_s` (metrics.json "
         "`outageEnd - outageStart`), `tickets_touched` (distinct `ticket_id` in taps.csv), `server_err_max_s` "
         "(per-tap error, see below), `board_err_max_s` (board-outbox.csv `occurred_at` minus taps.csv "
         "`occurred_at`), `folder`.", ""]

    L += ["## Size of the data", "", md(full.groupby("round").agg(
        outage_passes=("run", "count"), cells=("cell", "nunique"), taps=("intended", "sum"),
        taps_in_outage=("actions_in_outage", "sum"), skipped_steps=("skipped", lambda v: v.sum(min_count=1)),
        tickets_touched=("tickets_touched", "sum")).reset_index()), "",
        "- Source: `summary.csv` `intended`, `skipped`; metrics.json `actionsInOutage`. Full design only. "
        "`skipped` is blank in results/ (the column came with v2).",
        "- Ablation passes: " + ", ".join(f"{r}: {len(x)} passes, {int(x.intended.sum())} taps"
                                         for r, x in runs[runs.ablation != "none"].groupby("round")), ""]

    L += ["## H1-H5", "", md(hyp), "",
          "- Verdict wording is mechanical (pass criteria from the plan); read it with the caveats below.", ""]

    L += ["## RQ1: lost, duplicated, silent differences, conflicts", "",
          "Zero-failure bounds, full design. `upper95_one_sided` is the exact bound 1 - 0.05^(1/n) when there are "
          "0 failures (the plan's rule of three, 3/n, is next to it, for n of 30 or more). `cp95_*` is the two-sided 95% "
          "Clopper-Pearson interval.", "",
          md(bounds[["round", "fault", "outcome", "failures", "n", "unit", "cp95_high", "upper95_one_sided",
                     "rule_of_three"]]), "",
          "- Sources: `summary.csv` `lost`, `duplicated`, `intended` (taps), `silent_diff_intent` over "
          "`tickets_touched`, `conflicts_expected_409` vs `conflicts_shown`.",
          "- The unit is a tap (or a touched ticket). Taps within a run are not independent, so the bound per "
          f"tap is optimistic. Per run (a run fails if it has any lost, duplicated, silent-vs-intent or unshown "
          f"conflict): {bad_runs} failing of {len(full)} runs, one-sided 95% upper bound "
          f"{upper_one_sided(bad_runs, len(full)):.3f} per run.", ""]

    L += ["### silent_diff_vs_ref by round (the plan's measure)", "",
          md(full.groupby(["round", "fault"], sort=False).agg(runs=("run", "count"),
             silent_diff_vs_ref=("silent_diff_vs_ref", "sum"), ref_taps_differ=("ref_taps_differ", "sum"),
             runs_with_patient_cancels=("patient_cancels", lambda s: int((s > 0).sum())),
             runs_with_vs_ref_diff=("silent_diff_vs_ref", lambda s: int((s > 0).sum()))).reset_index()), "",
          "- Source: `summary.csv` `silent_diff_vs_ref`, `ref_taps_differ`, `patient_cancels`.",
          "- In results/ these come mostly from the script picking tickets by screen position (results/README.md "
          "limit 1). In results-v2 they are all in runs with patient cancels (results-v2/README.md).", ""]

    L += ["### Online-only comparison (counted from the scripts)", "", md(online), "",
          "- `online_only_refused` = metrics.json `actionsInOutage`: taps inside the outage window that a board "
          "with no offline mode would refuse and staff would redo by hand. For flapping it over-counts (the "
          "link is up half the window). The third round's online-only runs replace this.", ""]
    if online_board is not None and len(online_board):
        L += ["### Online-only board (round 3)", "", md(online_board), "",
              "- Source: rows with ablation `O` in `summary.csv`: `intended`, `lost`, `conflicts_shown` (listed "
              "as \"Not saved: no connection\"), `silent_diff_intent`. In the lost-replies cells the server saved "
              "the taps the board listed as not saved (results-v3/README.md).", ""]

    L += ["### Per cell (all rounds, all designs)", "", f"See `{o}/cells.md` ({len(cells)} rows).", ""]

    L += ["## RQ2: ablations vs full design", "",
          "- Test: exact Wilcoxon signed-rank, two-sided, on per-run differences paired by cell and seed (same "
          "cell and run number, so the same seed and planned taps). Pooled over the two cells per ablation "
          "(10 pairs; round 3 pairs each ablation with the full-design batch run the same way, `pair` in "
          "runs.csv). With 5 pairs per cell the smallest possible two-sided p is 0.0625, so per-cell rows give "
          "the direction only. Equal pairs are dropped; with every pair equal there is nothing to test.",
          "- `server_err_max_s` is used, not `ts_max_abs_s`: the oracle cannot match A1's taps (no keys), so "
          "`ts_max_abs_s` is 0 for A1.", "",
          md(abl[(abl.cells == "pooled")][["round", "ablation", "metric", "pairs", "ablation_mean", "full_mean",
                                           "ablation_max", "full_max", "pairs_ablation_higher", "pairs_equal",
                                           "pairs_ablation_lower", "wilcoxon_exact_p"]]), ""]

    L += ["## RQ3: catch-up time and text holds", "", md(catch), "",
          "- Source: `summary.csv` `catch_up_s` (metrics.json `catchUpMs`: link back to outbox empty). "
          "`outage_s_median` from metrics.json. Full design.", "",
          "### Text holds", "",
          md(holds[["round", "ablation", "run", "reason", "hold_s", "held_minus_outbox_empty_s",
                    "resumed_minus_outbox_empty_s"]].round(3)) if len(holds) else "No holds.", "",
          "- Source: oracle.txt section 5 (`held_at`, `resumed_at`) and metrics.json (outbox empty = "
          "`outageEnd + catchUpMs`). Blank `hold_s`: still open when the run was exported.", ""]

    L += ["## Tap-time error", "", md(tap_err), "",
          "- `server_err_s`: ticket column the server stamped (`arrived_at`, `called_at`, `closed_at` in "
          "tickets.csv) minus the harness's tap time (taps.csv `occurred_at`). Last tap per ticket and action; "
          "conflict taps left out. Same idea as oracle.txt section 4.",
          "- `board_err_s`: board-outbox.csv `occurred_at` minus taps.csv `occurred_at` (the harness's 1 s check).",
          "- Largest full-design `server_err_s` runs: "
          + "; ".join(f"{r['round']}/{r.run} {r.server_err_max_s} s"
                      for _, r in full.nlargest(4, "server_err_max_s").iterrows()), ""]

    if net:
        bp = net["by_period"]
        L += ["## Network profile (MTN probe, one check every 10 s)", "",
              f"- Span: {net['span'][0]:%a %d %b %H:%M} to {net['span'][1]:%a %d %b %H:%M} GMT. Files: "
              + ", ".join(f"`{f}`" for f in net["files"]) + ".",
              f"- RTT of successful checks, all: median {net['rtt_all']['p50']} ms, p90 {net['rtt_all']['p90']}, "
              f"p99 {net['rtt_all']['p99']}, max {net['rtt_all']['max']} ms (`rtt_ms`, `ok` = 1).",
              f"- Errors on failed checks (`error`): {net['errors']}. `gaierror` = the name lookup failed.",
              f"- Gaps over 30 s between checks: {net['gaps']} (mostly next to failures, where a failing check "
              "waits for its timeout).", "",
              "### Per probe file", "", md(net["by_file"]), "",
              "- `run_lengths_checks`: failed checks in a run of failures, then how many runs had that length. "
              "`longest_run_s` is the longest run by time (first failed check to the next good one).", "",
              md(bp), "",
              "- Burst = a run of consecutive failed checks. `duration_s` = first failed check to the next "
              "successful check.", "",
              "### By day", "", md(net["by_day"]), "",
              f"### Failure bursts of 30 s or more ({int((net['bursts'].duration_s >= 30).sum())})", "",
              md(net["bursts"][net["bursts"].duration_s >= 30]), "",
              f"RTT percentiles by hour: `{o}/probe_by_hour.md`.", ""]

    L += ["## Figures", "",
          "| File | Shows | Answers |", "|---|---|---|",
          "| `fig1-catch-up` | Catch-up time per run by outage size and fault, full design, one panel per round, "
          "60 s line | RQ3, H4 |",
          "| `fig2-tap-time-error` | ECDF of per-tap stored-time error, full design vs A1-A4, round 2 | RQ2 (A2, A3) |",
          "| `fig3-failure-bounds` | Observed lost taps and silent differences (0) with the exact 95% upper "
          "bound, per fault | RQ1, H1, H2 |",
          "| `fig4-network-by-hour` | Failed checks (%) and RTT median/p90/p99 by hour of day | network |",
          "| `fig5-network-timeline` | Probe coverage and failure bursts per day | network |", ""]

    caveats = HERE / "CAVEATS.md"
    if caveats.exists():
        L += ["## Threats and caveats", "", caveats.read_text().split("\n", 2)[-1].strip(), ""]
    return "\n".join(L)


# --- Main -------------------------------------------------------------------------------------------------

def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--results", nargs="*", type=Path,
                    default=sorted(d for d in (ROOT / "experiment").glob("results*") if (d / "summary.csv").exists()))
    ap.add_argument("--probe", nargs="*", type=Path, default=sorted((HERE / "probe").glob("*.csv")))
    ap.add_argument("--out", type=Path, default=HERE / "out")
    ap.add_argument("--no-figures", action="store_true")
    a = ap.parse_args(argv)
    a.out.mkdir(parents=True, exist_ok=True)

    loaded = [load_round(d) for d in a.results]
    runs = pd.concat([r for r, _, _ in loaded], ignore_index=True)
    taps = pd.concat([t for _, t, _ in loaded], ignore_index=True)
    holds = pd.concat([h for _, _, h in loaded if len(h)], ignore_index=True) if any(
        len(h) for _, _, h in loaded) else pd.DataFrame()
    runs.to_csv(a.out / "runs.csv", index=False)

    cells = save(cell_table(runs), a.out, "cells")
    bounds = save(bounds_table(runs), a.out, "bounds")
    abl = save(ablation_table(runs, taps), a.out, "ablations")
    catch = save(catch_up_table(runs), a.out, "catch_up")
    tap_err = save(tap_error_table(taps), a.out, "tap_error")
    online = save(online_only_table(runs), a.out, "online_only")
    online_board = save(online_only_board_table(runs), a.out, "online_only_board")
    if len(holds):
        h = holds.assign(held_at=holds.held_at.dt.strftime("%Y-%m-%d %H:%M:%S.%f"),
                         resumed_at=holds.resumed_at.dt.strftime("%Y-%m-%d %H:%M:%S.%f"))
        save(h.round(3), a.out, "holds")
    hyp = save(hypotheses(runs, bounds, abl, holds), a.out, "hypotheses")

    net = None
    if a.probe:
        p = load_probe(a.probe)
        b = bursts(p)
        net = probe_tables(p, b, a.out) | {"files": [f.name for f in a.probe]}
    if not a.no_figures:
        fig_catch_up(runs, a.out)
        fig_tap_error(taps, a.out)
        fig_bounds(bounds, a.out)
        if net:
            fig_probe_hour(p, a.out)
            fig_probe_timeline(p, b, a.out)
    (HERE / "RESULTS.md").write_text(results_md(runs, cells, bounds, abl, hyp, catch, tap_err, holds, online,
                                                net, a.out, online_board))
    print(md(hyp))
    return runs, taps, holds


if __name__ == "__main__":
    main()
