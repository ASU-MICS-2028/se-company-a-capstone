---
issue: 9
title: Intelligent component: data, baseline model and evaluation
workstream: intelligence
owner: Henry Kofi Brandoh
status: in-progress
milestone: M2 Core demo
depends_on: #1
---

# Intelligent component: data, baseline model and evaluation

Issue: [#9](https://github.com/ASU-MICS-2028/se-company-a-capstone/issues/9)

## Goal

The intelligent or data-driven part the brief requires. Rubric: Intelligent/Data-driven Components (5%), Innovative Use of Technologies (7%).

## Done when

- [x] Data source chosen and documented (licence, privacy)
- [x] Baseline model or algorithm with an evaluation metric
- [x] Served behind the interface defined in #7, runnable without the rest of the system
- [x] A model card: what it does, how well, its limits

## Inputs and outputs

- **Uses:** #1; the interface from #7 (agree it early)
- **Produces:** `intelligence/`; model card in `docs/`

## Steps

1. Find the data
2. Baseline, then evaluate
3. Wrap it in the agreed interface
4. Model card

## Out of scope

- Frontend

## Log

- 2026-11-14: Plan created with the repository setup.
- 2026-11-28: Step 1 started: synthetic clinic-day generator in `intelligence/` (not yet validated against ref [1]).
- 2026-11-28: Step 2: naive and M/M/c baselines scored (naive MAE 8.4 min, M/M/c 33.6 min). The simulation is too simple for a model to beat naive yet.
- 2026-12-05: Fixed the two M/M/c bugs from Joseph's review of #72 (k + 1 consultations; use the line whenever anyone is ahead). M/M/c MAE 33.6 → 8.3 min.
- 2026-12-14: Baseline M/M/c now uses Erlang B for the first in line, matching the backend (Eric's comment on #9). MAE still 8.3 min.
- 2026-12-15: Realistic generator (phone joiners, no-shows, breaks, priority moves), calibrated to Korle-Bu's 56.4%. GBM quantile, linear quantile and conformal ranges compared with both baselines on simulated days and on real call-centre data (Anonymous Bank). Served model in `intelligence/learned.py` (not wired into the backend). Model card in `docs/intelligence/model-card.md`.
