---
title: Synthetic clinic-day generator for the wait-time model
date: 2026-11-28
owner: Henry Kofi Brandoh
contributors: none
issue: "#9"
pr: "#71"
ai_used: yes
---

# Synthetic clinic-day generator for the wait-time model

## What changed

- New `intelligence/` folder with `requirements.txt`, so the `code / python (intelligence)` CI job now runs ruff and pytest.
- `intelligence/generator.py` simulates one outpatient clinic day:
  - arrivals: a Poisson count per opening hour (07:00 to 16:00), about 475 a day, more at dawn and about 20% more on Mondays;
  - doctors: 5 scheduled, each absent with probability 0.1, never fewer than 1 on duty;
  - consultations: lognormal, mean 5 minutes, never under 1 minute;
  - queue: first come, first served, to the first free doctor.
- 21 tests in `intelligence/tests/test_generator.py`.
- No real patient data. Published figures are cited; made-up values are marked `ASSUMPTION` in the code.

## Why

Step 1 of the [#9 plan](../plans/9-intelligent-component-data-baseline-model-and-evaluation.md) ("Find the data"). The [proposal](../docs/proposal/drafts/twen-clinic-queue.md) (section 7) commits to a validated synthetic generator, because no real wait data is available. The baselines and the model are trained and tested on it.

## Who did what

| Person | Part |
|---|---|
| Henry Kofi Brandoh | Owns #9; chose to start with the generator; reviews and merges |

## AI use

| Part of the change | Tool | What the AI did | What a person checked or changed |
|---|---|---|---|
| `generator.py` | Claude Code | Wrote the simulation and picked the `ASSUMPTION` values (dawn-peak shares, Monday factor, absence rate, service-time spread) | Henry read the assistant's summary and ran the tests |
| Tests | Claude Code | Wrote the 21 tests and ran them | Henry read the assistant's summary and ran the tests |
| README, this file, the learning note | Claude Code | Drafted them | Henry read the assistant's summary and ran the tests |

## How to check it

```bash
cd intelligence
python3 -m venv .venv && .venv/bin/pip install -r requirements.txt pytest ruff
.venv/bin/pytest -q                      # expect: 21 passed
.venv/bin/ruff check . --exclude .venv   # expect: All checks passed!
.venv/bin/python generator.py            # one line per weekday: patients, doctors, mean and max wait
```

Known limit: the `ASSUMPTION` values are not yet checked against the published summaries in proposal ref [1]. A Monday with 3 doctors gives about 5-hour waits, which may be too high.
