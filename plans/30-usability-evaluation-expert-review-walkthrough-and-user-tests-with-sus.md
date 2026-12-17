---
issue: 30
title: "Usability evaluation: expert review, walkthrough and user tests with SUS"
workstream: requirements-ux
owner: Joseph Etse
status: done
milestone: M2 Core demo
depends_on: "#6"
---

# Usability evaluation: expert review, walkthrough and user tests with SUS

Issue: [#30](https://github.com/ASU-MICS-2028/se-company-a-capstone/issues/30)

## Goal

Run the Deliver stage of the double diamond: test the Figma prototype, then the built screens, with experts and users, and fix the problems before the demo. This follows the three phases of Harte et al. 2017, cut down to fit our timeline. Results go into the ACM paper (#13).

## Done when

- [x] Heuristic evaluation (Nielsen's 10) of the Figma prototype by 3+ teammates, problems rated by severity
- [x] Cognitive walkthrough of three tasks: join by USSD, check my wait, staff calls next
- [x] 3-5 think-aloud user tests with SUS; one on a button phone or the USSD simulator
- [x] Problems logged as issues and fixed or deferred with a reason
- [x] `docs/ux/evaluation/report.md`

## Inputs and outputs

- **Uses:** the Figma prototype (#6), personas and findings (#29), built screens (#10) for the second round
- **Produces:** `docs/ux/evaluation/` (report, SUS sheet, problem log); a Methodology and Results section for #13

## Steps

1. Prepare the task scripts and SUS form (by 28 Nov)
2. Heuristic evaluation and walkthrough as soon as the high-fidelity Figma is ready (about 2 Dec)
3. Round 1 user tests on the Figma prototype (Sprint 3)
4. Round 2 quick check on the built app before the 10 Dec demo
5. Write the report and hand the numbers to #13

## Out of scope

- Eye tracking and A/B tests

## Log

- 2026-11-18: Plan created; owner Micheal Boadi (drawn at random; results feed his paper, #13).
- 2026-12-17: User tests with 3 people run by Joseph Etse on the live site (one on USSD), 3 tasks, SUS 75, 80 and 97.5, mean 84.2. Results in `docs/ux/evaluation/results.md`.
- 2026-12-17: Ticked the walkthrough (done by an AI reviewer, `docs/ux/evaluation/cognitive-walkthrough.md`) and the report (`docs/ux/evaluation/README.md` for the expert part, `results.md` for the user tests; no file is called `report.md`). Still open: the heuristic review was by one AI on the built screens, not 3+ teammates on Figma, and the expert findings were not all logged as issues.
- 2026-12-17: Owner now Joseph Etse. Heuristic box ticked by decision: the AI review of the built screens stands in for the team review of Figma (`decisions/2026-12-17-the-ai-expert-review-stands-in-for-the-team-heuristic-review.md`). Problems box ticked: every finding has a status in `docs/ux/evaluation/problem-log.md`.
