---
issue: 18
title: Integration: wire frontend, backend and intelligent component end to end
workstream: backend
owner: Kobina Opei Jr.
status: done
milestone: M2 Core demo
depends_on: #8, #9, #10
---

# Integration: wire frontend, backend and intelligent component end to end

Issue: [#18](https://github.com/ASU-MICS-2028/se-company-a-capstone/issues/18)

## Goal

Make the parts work as one system for the 10 Dec checkpoint. Rubric: Integration and Performance (5%).

## Done when

- [x] The core user story runs end to end on one machine with one command
- [x] Integration tests in CI
- [x] Basic performance figures recorded (latency, throughput)

## Inputs and outputs

- **Uses:** #8, #9, #10
- **Produces:** `docker-compose.yml` or equivalent; tests

## Steps

1. Replace mocks and stubs with the real services
2. Integration tests
3. Measure

## Out of scope

- Nothing listed yet

## Log

- 2026-11-14: Plan created with the repository setup.
- 2026-12-05: Step 1 for the frontend: `src/api/http.ts` replaces the mock when `VITE_API_BASE_URL` is set; `scripts/demo.sh` runs it all with one command; 9 integration tests and a CI workflow. Works against the stacked backend PRs (#70 to #95); the boxes are ticked once those are on `main`.
- 2026-12-06: The backend stack and #97 merged. On `main`, `scripts/demo.sh --test` passes 9 of 9, and the `integration` workflow runs them in CI (9 passed). Speed figures in `docs/performance/2026-12-06-integrated-load-test.md`: 0 failures in all runs; 95 % under 30 ms at pilot size; 138 requests a second at a 100-user burst on one process; a new patient shows on the board within 15 s.
