---
title: Third experiment runs, special scenarios, online-only board and the analysis add-on
date: 2026-12-15
owner: Joseph
contributors: none
issue: "#13"
pr: "#135"
ai_used: yes
---

# Third experiment runs, special scenarios, online-only board and the analysis add-on

## What changed

`experiment/results-v3/` holds the third runs of the offline board experiment (15 Dec):

- special scenarios S1 to S8, 10 runs each, with the plan's pass criteria checked by the script;
- the online-only comparison board on the 12 core cells, 5 runs each;
- the extra runs asked for in PR #129 (A1 with many lost replies, an A2 scenario, A4 with real text holds);
- real-time outages (S9) and core grid runs 6 to 10.

The harness code for these is in the same PR: `frontend/e2e/tests/experiment/scenarios.pw.ts`, a `lost-replies-many` fault, walk-in taps, a dry worker in `scripts/experiment.py`, and an online-only build switch (`VITE_ABLATE_ONLINE_ONLY`, read only by experiment builds) with a unit test. The measured cells wait for the MTN probe.

## Why

Issue #13. These are the parts of the plan the first two sets of runs left out, and PR #129 found that A1, A2 and A4 had not been given a fair chance to fail.

## Who did what

| Person | Part |
|---|---|
| Joseph | Asked for the runs |

## AI use

| Part of the change | Tool | What the AI did |
|---|---|---|
| Harness code and unit test | Claude Code | Wrote the scenario scripts, the new fault, walk-in taps, the dry worker and the online-only switch |
| Runs and `experiment/results-v3/` | Claude Code | Ran the batches on the local stack, exported the files, made the CSVs and wrote the README |

## How to check it

Open `experiment/results-v3/README.md`, then `scenarios.csv` and `summary.csv`. `grep -rE '(^|[^0-9a-f-])\+?233[0-9]{9}([^0-9]|$)' experiment/results-v3` finds nothing. Unit tests: `npx playwright test --project=unit` in `frontend/e2e`, and `npx vitest run src/offline` in `frontend`.
