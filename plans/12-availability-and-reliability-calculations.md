---
issue: 12
title: Availability and reliability calculations
workstream: quality
owner: Joseph Etse
status: in-progress
milestone: M3 Final and ASERC
depends_on: #7
---

# Availability and reliability calculations

Issue: [#12](https://github.com/ASU-MICS-2028/se-company-a-capstone/issues/12)

## Goal

Dependability computations for the components. The instructor's research area, so expect Q&A on this.

## Done when

- [x] Availability per component from MTBF and MTTR, and for the system (series and parallel)
- [x] Reliability over a stated period
- [x] Assumptions sourced; at least one figure measured from our own tests or a load test
- [x] Results feed the paper's evaluation

## Inputs and outputs

- **Uses:** #7 component diagram; knowledge notes on availability
- **Produces:** `docs/quality/availability-reliability.md`

## Steps

1. List the components and how they are arranged (series or parallel)
2. Gather MTBF and MTTR figures or estimates
3. Compute and show the working
4. Measure what we can

## Out of scope

- Full chaos testing

## Log

- 2026-11-14: Plan created with the repository setup.
- 2026-11-14: Gap: knowledge/ has no notes on availability, MTBF/MTTR or reliability yet. The lectures so far have not covered the maths (see knowledge/course-remaining-topics.md). Add notes when it is taught, or from Sommerville ch. 10-11.
- 2026-12-03: First full calculation in `docs/quality/availability-and-reliability.md`, made by `docs/quality/availability.py`. Staff board 0.966 cloud only, 0.9989 with the offline PWA (demo host). Measured: a 60 s load test (2,501 requests, 0 failures) and restart times under 0.6 s. The paper box stays open until the evaluation section cites it.
- 2026-12-17: Ticked: the paper's evaluation gives 0.966, 0.9989 and 0.9795 from `docs/quality/availability-and-reliability.md`.
