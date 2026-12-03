---
issue: 5
title: Requirements: functional, non-functional, user stories with acceptance criteria
workstream: requirements-ux
owner: Liza Aikins
status: in-progress
milestone: M2 Core demo
depends_on: #1
---

# Requirements: functional, non-functional, user stories with acceptance criteria

Issue: [#5](https://github.com/ASU-MICS-2028/se-company-a-capstone/issues/5)

## Goal

The requirements documentation the docs package needs. Rubric: Requirements and UX Design (5%).

## Done when

- [x] Functional requirements with IDs
- [x] Non-functional requirements with measurable targets: performance, usability, privacy, security, availability, reliability
- [x] User stories with acceptance criteria, prioritised (MoSCoW)
- [x] A traceability table from story to requirement, later linked to tests

## Inputs and outputs

- **Uses:** #1 decision; Prosit traceability approach (learnings/)
- **Produces:** `docs/requirements/`

## Steps

1. Draft the stories from the personas
2. Derive FRs and NFRs, and give every NFR a number we can test
3. Review with #6 and #7 owners

## Out of scope

- Wireframes (#6)

## Log

- 2026-11-14: Plan created with the repository setup.
- 2026-12-03: Joseph (SM) drafted `docs/requirements/` (matrix in six classes plus constraints, 14 user stories, traceability) because #5 was overdue. A draft for Liza to review, correct and own; the open questions are in `traceability.md`.
- 2026-12-03: Liza reviewed Joseph's draft, agreed with most of it and changed it where she disagreed. She added update texts (FR31, US15, Should), made the purpose notice a Must, dropped hashing (CON15), and settled the open questions in `traceability.md`.
