---
title: Naive and M/M/c baselines, scored on simulated clinic days
date: 2026-11-28
owner: Henry Kofi Brandoh
contributors: none
issue: "#9"
pr: "#72"
ai_used: yes
---

# Naive and M/M/c baselines, scored on simulated clinic days

## What changed

- `intelligence/port.py`: a copy of the predictor port from the [interface doc](https://github.com/ASU-MICS-2028/se-company-a-capstone/pull/56) (`QueueSnapshot`, `WaitRange`, `Predictor`, and the feature order).
- `intelligence/snapshots.py`: for every simulated patient, what the backend would know when they join, and how long they really waited.
- `intelligence/baselines.py`: the naive rule (exactly as the interface doc says) and M/M/c (range rules in a [proposed decision](../decisions/2026-11-28-mmc-baseline-range.md)).
- `intelligence/evaluate.py`: scores each method by MAE, share within ±15 minutes, share of real waits inside the range, and range width, overall and by doctors on duty. Days 0–199 are kept for training; days 200–249 are the test set.
- 16 new tests (37 in all).

First results (test set, 24,679 patients):

| Method | MAE (min) | Within 15 min | Inside range | Range width (min) |
|---|---|---|---|---|
| naive | 8.4 | 0.839 | 0.923 | 42.1 |
| mmc | 8.3 | 0.840 | 0.549 | 12.6 |

Both baselines are nearly perfect because the simulation is too simple. M/M/c's first version scored 33.6 minutes because of two bugs Joseph found in review (see the [decision](../decisions/2026-11-28-mmc-baseline-range.md) history) ([learning](../learnings/a-simple-simulation-makes-the-naive-rule-almost-perfect.md)).

## Why

Step 2 of the [#9 plan](../plans/9-intelligent-component-data-baseline-model-and-evaluation.md) ("Baseline, then evaluate"). The learned model must beat both baselines (proposal section 3).

## Who did what

| Person | Part |
|---|---|
| Henry Kofi Brandoh | Owns #9; reviews and merges |

## AI use

| Part of the change | Tool | What the AI did | What a person checked or changed |
|---|---|---|---|
| Port copy, snapshots, baselines, evaluation | Claude Code | Wrote the code, chose the rolling window of 20 and the M/M/c overload rule, ran the evaluation | Not yet checked |
| Tests | Claude Code | Wrote 16 tests, including hand-worked Erlang C and naive examples | Not yet checked |
| Decision and learning notes, this file | Claude Code | Drafted them | Not yet checked |

## How to check it

```bash
cd intelligence
.venv/bin/pytest -q                      # expect: 37 passed
.venv/bin/ruff check . --exclude .venv   # expect: All checks passed!
.venv/bin/python evaluate.py             # about 40 s; prints the table above
```

Known limits: the evaluation takes about 40 seconds, mostly in the M/M/c overload maths. The 17.5-minute start-of-day default (from the staff survey) differs from the 5-minute mean in the generator (from the Obuasi study); see the README.
