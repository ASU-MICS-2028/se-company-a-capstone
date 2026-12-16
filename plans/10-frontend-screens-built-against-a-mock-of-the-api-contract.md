---
issue: 10
title: Frontend: screens built against a mock of the API contract
workstream: frontend
owner: Kobina Opei Jr.
status: doing
milestone: M2 Core demo
depends_on: #6, #7
---

# Frontend: screens built against a mock of the API contract

Issue: [#10](https://github.com/ASU-MICS-2028/se-company-a-capstone/issues/10)

## Goal

The user interface, built in parallel with the backend by mocking the contract. Rubric: Functionality (10%), Visuals.

## Done when

- [x] Core screens from #6 implemented
- [x] Runs against a mock server generated from `openapi.yaml`, then against the real backend
- [ ] Accessibility checks: labels, contrast, keyboard and screen reader

## Inputs and outputs

- **Uses:** `docs/ux/` wireframes; `docs/architecture/openapi.yaml`
- **Produces:** `frontend/`

## Steps

1. Scaffold and mock server
2. Screens, one PR each
3. Accessibility pass

## Out of scope

- Backend logic

## Log

- 2026-11-14: Plan created with the repository setup.
- 2026-11-27 to 2026-12-06: Built in PRs #63 (scaffold), #66 (mock API and queue screen), #67 (staff actions), #68 (patient page), #78, #83 and #84 (offline board), all merged. Every web screen in [the wireframes](../docs/ux/low-fi-wireframes.md) is built except Sign in and Today's service, which are in Joseph's #139 (#91, #54).
- 2026-12-06: #97 (#18) put the board and patient page on the real backend; the contract test checks the mock against `openapi.yaml`.
- 2026-12-16: Automated (axe) and keyboard-only accessibility check by Claude Code: 0 violations on `main` and on #143 ([results](../docs/quality/accessibility/2026-12-16-axe-and-keyboard-check.md)). Contrast is only proven on #143's flat colours. The third box waits for a screen-reader pass by a person.
