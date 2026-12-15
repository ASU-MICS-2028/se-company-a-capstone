---
title: Analysis script, tables and figures for the offline board experiment
date: 2026-12-15
owner: Joseph
contributors: none
issue: "#13"
pr: "#129"
ai_used: yes
---

# Analysis script, tables and figures for the offline board experiment

## What changed

New folder `experiment/analysis/`:

- `analyse.py` reads every `experiment/results*/` folder and the MTN probe CSVs, and writes tables (CSV and Markdown), five figures (PNG and SVG) and `RESULTS.md`. A new round, such as `results-v3`, is picked up with no change to the script.
- `RESULTS.md` lists the numbers the paper may need, each with the file and column it came from: H1 to H5 against the plan's pass criteria, exact (Clopper-Pearson) bounds for the zero-failure outcomes, ablation against full design paired by cell and seed (exact Wilcoxon signed-rank), catch-up times, text holds, tap-time error and the network profile. Notes and tables only, no paper text.
- `CAVEATS.md` holds the threats and caveats list, edited by hand and copied into `RESULTS.md`.
- `probe/` is a snapshot of the two MTN probe files (times, status, round trip and error class only).
- `test_analyse.py` checks that the counts match each `summary.csv` and the raw files, and checks the bound and test maths.

## Why

Issue #13 (the paper) and #9. The plan ([offline-board-experiment.md](../docs/quality/offline-board-experiment.md)) gives Sun 13 Dec for the analysis, and the results from #125 and #128 are in.

## Who did what

| Person | Part |
|---|---|
| Joseph | Asked for the analysis and set what it should cover |

## AI use

| Part of the change | Tool | What the AI did |
|---|---|---|
| `analyse.py`, `test_analyse.py`, `requirements.txt` | Claude Code | Wrote the script and its self-check, chose the tests (Clopper-Pearson, exact Wilcoxon signed-rank) and ran them |
| `out/`, figures, `RESULTS.md` | Claude Code | Generated them from the committed results and the probe snapshot |
| `CAVEATS.md` | Claude Code | Wrote the caveats from the two results READMEs and from checks on the raw files (A1's single lost reply per run, the recall effect in oracle check 4, hold timing) |
| `probe/` | Claude Code | Copied the probe files as they stood on 15 Dec, about 00:29 GMT, after checking they hold no personal data |

## How to check it

```
python3 -m venv experiment/analysis/.venv
experiment/analysis/.venv/bin/pip install -r experiment/analysis/requirements.txt
experiment/analysis/.venv/bin/python experiment/analysis/analyse.py
experiment/analysis/.venv/bin/python -m unittest experiment/analysis/test_analyse.py
```

The first command prints the H1 to H5 table. The tests should report 9 passed. `git status` should show no change to the committed `out/` files or `RESULTS.md`.
