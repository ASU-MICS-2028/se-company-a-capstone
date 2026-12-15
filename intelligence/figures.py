"""Figures for the paper from results/results.json (run evaluate.py first).

ACM two-column size: one column is 3.33 in wide. Greyscale only, with hatching and markers,
so the figures read in print. Each figure is saved as PNG (300 dpi) and SVG in figures/.

    python figures.py
"""

from __future__ import annotations

import json
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt

HERE = Path(__file__).parent
OUT = HERE / "figures"
COLUMN = 3.33
NAMES = {"naive": "Naive", "mmc": "M/M/c", "gbm_point": "GBM (point)", "gbm_quantile": "GBM quantile",
         "gbm_quantile_conformal": "GBM quantile + conformal", "linear_quantile": "Linear quantile",
         "linear_quantile_conformal": "Linear quantile + conformal"}
GREYS = ["0.9", "0.6", "0.2"]
HATCHES = ["", "///", ""]

plt.rcParams.update({"font.size": 7, "font.family": "sans-serif", "axes.spines.top": False,
                     "axes.spines.right": False, "axes.linewidth": 0.6, "xtick.major.width": 0.6,
                     "ytick.major.width": 0.6, "svg.fonttype": "none", "hatch.linewidth": 0.5})


def _save(fig, name: str) -> None:
    OUT.mkdir(exist_ok=True)
    fig.savefig(OUT / f"{name}.png", dpi=300, bbox_inches="tight")
    fig.savefig(OUT / f"{name}.svg", bbox_inches="tight")
    plt.close(fig)


def accuracy(res: dict) -> None:
    """MAE and share of patients who waited >15 min longer than the guess, simulated base scenario."""
    s = res["scenarios"]["base (realistic, 5 min)"]["scores"]
    methods = [m for m in NAMES if m in s]
    fig, axes = plt.subplots(1, 2, figsize=(COLUMN, 1.9), sharey=True)
    for ax, key, label in ((axes[0], "mae", "Mean absolute error (min)"),
                           (axes[1], "under_by_tol", "Waited >15 min longer\nthan the guess (share)")):
        vals = [s[m][key] for m in methods]
        ax.barh(range(len(methods)), vals, color="0.55", edgecolor="black", linewidth=0.4, height=0.6)
        for i, v in enumerate(vals):
            ax.text(v, i, f" {v:.1f}" if key == "mae" else f" {v:.2f}", va="center", fontsize=6)
        ax.set_xlabel(label)
        ax.set_xlim(0, max(vals) * 1.3)
    axes[0].set_yticks(range(len(methods)), [NAMES[m] for m in methods])
    axes[0].invert_yaxis()
    _save(fig, "fig-accuracy-simulated")


def ranges(res: dict) -> None:
    """Share of real waits inside the range against the range's width, with the target share."""
    s = res["scenarios"]["base (realistic, 5 min)"]["scores"]
    fig, axes = plt.subplots(1, 2, figsize=(COLUMN, 2.3), sharey=True)
    markers = {"naive": "s", "mmc": "o", "gbm_quantile": "^", "gbm_quantile_conformal": "v",
               "linear_quantile": "D", "linear_quantile_conformal": "P"}
    for ax, name, target in ((axes[0], "50", 0.5), (axes[1], "80", 0.8)):
        for m, mk in markers.items():
            if m in s and f"cover_{name}" in s[m]:
                ax.plot(s[m][f"width_{name}"], s[m][f"cover_{name}"], mk, color="black", mfc="white"
                        if "conformal" not in m else "0.3", ms=5, mew=0.7, label=NAMES[m], linestyle="none")
        ax.axhline(target, color="0.5", linewidth=0.6, linestyle="--")
        ax.set_title(f"{name}% range", fontsize=7)
        ax.set_xlabel("Mean width (min)")
        ax.set_ylim(0, 1)
        ax.set_xlim(left=0)
    axes[0].set_ylabel("Share of waits inside")
    handles, labels = axes[0].get_legend_handles_labels()
    fig.legend(handles, labels, fontsize=5.5, frameon=False, loc="lower center", ncol=3, handletextpad=0.2,
               bbox_to_anchor=(0.5, -0.02))
    fig.tight_layout(w_pad=1.0, rect=(0, 0.17, 1, 1))
    _save(fig, "fig-ranges-simulated")


def sensitivity(res: dict) -> None:
    """MAE of three methods under each generator setting (one change at a time)."""
    sc = res["scenarios"]
    methods = ["naive", "mmc", "gbm_quantile_conformal"]
    names = list(sc)
    fig, ax = plt.subplots(figsize=(COLUMN, 2.6))
    h = 0.26
    for k, m in enumerate(methods):
        vals = [sc[n]["scores"][m]["mae"] for n in names]
        ax.barh([i + (k - 1) * h for i in range(len(names))], vals, height=h, color=GREYS[k],
                hatch=HATCHES[k], edgecolor="black", linewidth=0.4, label=NAMES[m])
    ax.set_yticks(range(len(names)), names)
    ax.invert_yaxis()
    ax.set_xlabel("Mean absolute error (min), simulated test days")
    ax.legend(fontsize=6, frameon=False, loc="lower center", bbox_to_anchor=(0.4, 1.0), ncol=3,
              handletextpad=0.3, columnspacing=0.8)
    _save(fig, "fig-sensitivity")


def bank(res: dict) -> None:
    """The same comparison on the real call-centre data."""
    if "bank" not in res:
        return
    s = res["bank"]["scores"]
    methods = [m for m in NAMES if m in s]
    fig, ax = plt.subplots(figsize=(COLUMN, 1.7))
    vals = [s[m]["mae"] for m in methods]
    ax.barh(range(len(methods)), vals, color="0.55", edgecolor="black", linewidth=0.4, height=0.6)
    for i, v in enumerate(vals):
        ax.text(v, i, f" {v:.2f}", va="center", fontsize=6)
    ax.set_yticks(range(len(methods)), [NAMES[m] for m in methods])
    ax.invert_yaxis()
    ax.set_xlim(0, max(vals) * 1.25)
    ax.set_xlabel("Mean absolute error (min), real call-centre queue (1999)")
    _save(fig, "fig-accuracy-call-centre")


if __name__ == "__main__":
    results = json.loads((HERE / "results" / "results.json").read_text())
    for f in (accuracy, ranges, sensitivity, bank):
        f(results)
    print("figures in", OUT.name + "/")
