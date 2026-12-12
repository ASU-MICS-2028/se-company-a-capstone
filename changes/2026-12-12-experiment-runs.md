---
title: Experiment runs and raw results for the analysis
date: 2026-12-12
owner: Joseph
contributors: none
issue: "#13"
pr: "#125"
ai_used: yes
---

# Experiment runs and raw results for the analysis

## What changed

- The offline board experiment ran on 11–12 Dec: the 16-cell core grid at 5 runs a cell, and ablations A1–A4 on the 25-action cells at 5 runs each. The raw files and a summary table are in `experiment/results/`, with a README that lists what ran, the set-up, every change from the plan, the harness fixes and the known limits. No conclusions: those are for the analysis.
- `scripts/experiment.py`: the commands the harness was missing. `fresh-db` resets a database used only for the experiment, `export` runs the oracle checks and saves tickets and events (no phone numbers), `cloud` makes USSD joins and cancels with made-up numbers, and `summary` builds `summary.csv`.
- Ablation switches A1–A4 in the board (`frontend/src/offline/ablations.ts`), read from `VITE_ABLATE_*` only. Without them the board works exactly as before; unit tests cover both.
- Harness fixes found during the runs: seeded tickets get distinct issue times, a 60 s wait for the board between taps, and the preview proxy opens a new connection per request.
- Tag `experiment-v1` marks the code the runs used. It is on this branch, not on `main`.

## Why

Issue #13: the paper needs measured results for RQ1–RQ3, and Henry's analysis needs the raw data. Plan: [offline-board-experiment.md](../docs/quality/offline-board-experiment.md).

## Who did what

| Person | Part |
|---|---|
| Joseph | Asked for the runs, ran the network probe used by the "measured" cells, reviews |

## AI use

| Part of the change | Tool | What the AI did |
|---|---|---|
| `scripts/experiment.py` | Claude Code | Wrote the fresh-db, export, cloud and summary commands |
| Ablation switches and their tests | Claude Code | Wrote `ablations.ts`, the changes in `commands.ts` and `sync.ts`, and the unit tests |
| Harness fixes | Claude Code | Found the causes of the failing runs and wrote the three fixes |
| Runs and `experiment/results/` | Claude Code | Set up the local stack, ran the batches, exported the files, wrote the results README |

## How to check it

```
python3 -m unittest discover -s tests
cd frontend && npx vitest run src/offline && npm run typecheck && npm run lint
grep -rE '\+233|2332440' experiment/results   # nothing
```

Open `experiment/results/README.md`, then `summary.csv`.
