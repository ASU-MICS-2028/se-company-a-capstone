---
issue: 11
title: Quality plan: test plan, CI pipeline and risk register
workstream: quality
owner: Joseph Etse
status: in-progress
milestone: M2 Core demo
depends_on: none
---

# Quality plan: test plan, CI pipeline and risk register

Issue: [#11](https://github.com/ASU-MICS-2028/se-company-a-capstone/issues/11)

## Goal

The quality engineering evidence. Rubric: Testing and Quality (5%), Code Quality (5%).

## Done when

- [x] Test plan covering unit, integration, system and acceptance tests, mapped to requirements
- [x] GitHub Actions CI running tests and lint on every PR
- [x] Risk assessment and mitigation register

## Inputs and outputs

- **Uses:** #5 requirements as they land
- **Produces:** `docs/quality/`; `.github/workflows/`

## Steps

1. CI now (the index check already runs)
2. Test plan skeleton, filled in as #5 lands
3. Risk register

## Out of scope

- Availability maths (#12)

## Log

- 2026-11-14: Plan created with the repository setup.
- 2026-12-03: Test plan v1 in `docs/quality/test-plan.md`: four levels, environments, an inventory of the 160 tests on `main` (counted by running them), 10 acceptance scenarios, a requirements mapping to re-key when #5 merges, and the non-functional checks. CI (`code.yml`) and the risk register are already on `main`.
- 2026-12-17: Ticked CI (`.github/workflows/checks.yml`, `code.yml` and `integration.yml` run tests and lint, ruff and npm lint, on every PR) and the risk register (`docs/quality/risk-register.md`).
