---
title: Wait-time models compared on a realistic simulation and on real call-centre data, with a served model and a model card
date: 2026-12-15
owner: Joseph Etse
contributors: Henry Kofi Brandoh (first generator, baselines and evaluation this builds on)
issue: "#9"
pr: "#<to fill>"
ai_used: yes
---

# Wait-time models compared on a realistic simulation and on real call-centre data, with a served model and a model card

## What changed

- `intelligence/generator.py`: phone joiners who reach the clinic later or never, priority moves, doctors who start late and take a break. `SIMPLE` keeps the first generator. Calibrated so 56.5% wait 120 min or more (Korle-Bu: 56.4%).
- `intelligence/snapshots.py`: open tickets of absent patients count in `position`, not in `arrived_ahead`; priority patients are behind other priority patients only.
- New `models.py`, `learned.py`, `realdata.py`, `figures.py`; `evaluate.py` rewritten to train, calibrate and test by day, with eight sensitivity settings and the real-data check.
- Served model files in `intelligence/models/`, all numbers in `intelligence/results/results.json`, notes in `intelligence/RESULTS.md`, figures in `intelligence/figures/`.
- Model card: `docs/intelligence/model-card.md`. README results table updated.
- Three decisions (status proposed) and one learning.

## Why

Issue #9's plan: a model behind the predictor port, evaluated against the baselines, with a model card. The README's "Still to do" items 1 to 4 and the open question on consultation time.

## Who did what

| Person | Part |
|---|---|
| Joseph Etse | Asked for the work and set its scope; reviews the PR |
| Henry Kofi Brandoh | Owns #9; the first generator, snapshots and baselines this builds on |

## AI use

| Part of the change | Tool | What the AI did |
|---|---|---|
| Generator effects and calibration | Claude Code | Wrote the new effects, chose the `ASSUMPTION` values and checked the 120-minute share against Korle-Bu |
| Models, metrics and evaluation | Claude Code | Wrote `models.py` and `evaluate.py`, trained every model and ran the sensitivity settings |
| Real-data check | Claude Code | Found a dataset that downloads without a login, read its terms, wrote the fetch script and loader, ran the check |
| Served model | Claude Code | Wrote `learned.py` and its tests (valid ranges, speed budget, version pin) |
| Docs | Claude Code | Wrote RESULTS.md, the model card, the decisions, the learning and this file; drew the figures |

## How to check it

```bash
cd intelligence
python3 -m venv .venv && .venv/bin/pip install -r requirements.txt pytest ruff
.venv/bin/pytest -q                                  # 65 passed
.venv/bin/ruff check . --exclude .venv               # All checks passed
OMP_NUM_THREADS=2 .venv/bin/python evaluate.py       # same simulated tables as RESULTS.md
.venv/bin/python learned.py                          # four example ranges, method gbm
```
