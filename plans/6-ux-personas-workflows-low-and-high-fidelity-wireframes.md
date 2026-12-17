---
issue: 6
title: UX: personas, workflows, low- and high-fidelity wireframes
workstream: requirements-ux
owner: Liza Aikins
status: in-progress
milestone: M2 Core demo
depends_on: #1
---

# UX: personas, workflows, low- and high-fidelity wireframes

Issue: [#6](https://github.com/ASU-MICS-2028/se-company-a-capstone/issues/6)

## Goal

The UX artifacts for the docs package. Rubric: Requirements and UX Design (5%); also supports Ethics and Inclusion.

## Done when

- [x] Two or more personas, including one with an accessibility need
- [x] User flow for each core story
- [x] Low-fi wireframes, then high-fi (Figma) (hi-fi exported to docs/ux/hifi/ on 17 Dec)
- [x] Usability and accessibility considerations listed (WCAG points we meet)

## Inputs and outputs

- **Uses:** #1 decision; Prosit 1 persona and flow work
- **Produces:** `docs/ux/`; a Figma link in the README

## Steps

1. Personas
2. Flows
3. Low-fi, then review, then high-fi
4. Usability notes

## Out of scope

- Building screens (#10)

## Log

- 2026-11-14: Plan created with the repository setup.
- 2026-12-06: Personas (Adwoa, Kwame and Maame Akosua, Nurse Comfort) and the as-is journey map in `docs/ux/`. Adwoa's language changed (decision of 6 Dec).
- 2026-12-06: User flows for the nine core stories (`docs/ux/user-flows.md`). Low-fi wireframes complete in Figma (Joseph's seven plus eight by Liza: USSD menu, remaining ticket states, sign-in, today's service, mark-missed confirm), exported to `docs/ux/wireframes/`. Hi-fi next.
- 2026-12-16: Accessibility list in `docs/ux/accessibility.md`: needs against design choices, the WCAG 2.2 AA points we meet, and what is still missing. Screen-reader notes for six key screens added to the Figma hi-fi page. Hi-fi export to the repo still to do.
- 2026-12-17: Hi-fi design (Direction A, "Frosted clinic") exported from Figma: 39 frames (15 web pages, 12 USSD and SMS screens, 11 staff board screens and the screen-reader notes) to `docs/ux/hifi/`, listed in `docs/ux/hi-fi-designs.md`.
- 2026-12-17: Kobina agreed to the accessibility proposals on #147: 1 and 2a built (#149, #150); 2b, 3 and 4 after ASERC as ACC11–ACC13 (Won't this term); 5 future work. Decision recorded; matrix and accessibility list updated.
