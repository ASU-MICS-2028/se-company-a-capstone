---
title: Measured cells (H4) and the analysis rerun over all rounds
date: 2026-12-16
owner: Joseph
contributors: none
issue: "#13"
pr: "#152"
ai_used: yes
---

# Measured cells (H4) and the analysis rerun over all rounds

## What changed

`experiment/results-measured/` holds the measured cells of the offline board experiment. They replay the finished MTN probe (14 to 16 Dec), with a new cell that starts each run at a failure in the trace. The harness keeps the trace playing while the board catches up. `experiment/analysis/` now reads results-v3 and results-measured, uses the finished probe file in place of the 15 Dec snapshot, and has new tables (online-only board, probe per file). RESULTS.md, CAVEATS.md and `out/` are updated.

## Why

Issue #13. H4 (catch-up within 60 s on measured MTN conditions) could not be tested until the probe had run through working days.

## Who did what

| Person | Part |
|---|---|
| Joseph | Ran the MTN probe and asked for the runs |

## AI use

| Part of the change | Tool | What the AI did |
|---|---|---|
| Harness changes and unit test | Claude Code | Kept the trace playing through catch-up, added the failure-start cell and its test |
| Runs and `experiment/results-measured/` | Claude Code | Ran the measured cells on the local stack, exported the files and wrote the README |
| Analysis | Claude Code | Changed `analyse.py` and its tests for round 3 and the measured runs, reran it, and updated CAVEATS.md |

## How to check it

Open `experiment/results-measured/README.md`, then `experiment/analysis/RESULTS.md` (H1 to H5 table and the network section). Analysis tests: `python -m unittest experiment/analysis/test_analyse.py` after `pip install -r experiment/analysis/requirements.txt`.
