---
title: Usability expert review, cognitive walkthrough and accessibility check of the built screens
date: 2026-12-16
owner: Joseph Etse
contributors: none
issue: "#30"
pr: "#<PR number, once open>"
ai_used: yes
---

# Usability expert review, cognitive walkthrough and accessibility check of the built screens

## What changed

A new folder, [docs/ux/evaluation/](../docs/ux/evaluation/README.md), with the expert part of the usability evaluation:

- a heuristic review (Nielsen's 10) of the patient web page, the staff board and the USSD menu: 28 findings, rated 0 at severity 4, 5 at 3, 14 at 2 and 9 at 1, each with evidence and a suggested fix, and every USSD screen written out;
- a cognitive walkthrough of the core tasks for Adwoa (join and cancel by USSD), Kwame (join on the web, know when to leave) and Nurse Comfort (check in, call next, walk-in offline, reconnect, conflict, prescriber away);
- an automated accessibility check: axe-core found 0 violations on 17 page states; contrast, target sizes, reflow and zoom are recorded;
- a ready-to-run protocol for 3 to 5 user tests with five tasks and SUS;
- 26 screenshots on mock data, and the two scripts that made the evidence.

No code was changed. **No user test and no SUS questionnaire was run**, so there are no participants or scores.

## Why

#30 is due on 17 Dec and nothing had been done on it. Joseph asked for the expert part tonight so the paper's usability-evaluation section has something honest to report, and so the team has a protocol for the real tests.

## Who did what

| Person | Part |
|---|---|
| Joseph Etse | Asked for the review, set its scope and the honesty rules (no invented users or scores), reviews the result |

## AI use

| Part of the change | Tool | What the AI did |
|---|---|---|
| Heuristic review | Claude Code (Opus 5.5) | Ran the frontend on the mock API, took the screenshots with Playwright, read the screen code, and wrote and rated all 28 findings and their fixes |
| USSD screens | Claude Code (Opus 5.5) | Wrote `ussd_render.py`, which draws every screen with the backend's own functions, and checked them against the tests |
| Cognitive walkthrough | Claude Code (Opus 5.5) | Played the three personas from `personas.md` and answered the four questions for each step |
| Accessibility check | Claude Code (Opus 5.5) | Wrote `review.mjs`, ran axe-core 4.14.1 on 17 page states, measured target sizes and sideways scrolling, and calculated the contrast ratios |
| User-test protocol | Claude Code (Opus 5.5) | Wrote the five tasks, the consent line, the notes sheet and the SUS form with its scoring |
| This change file | Claude Code (Opus 5.5) | Drafted it |

## How to check it

1. Open [docs/ux/evaluation/README.md](../docs/ux/evaluation/README.md) and follow the links.
2. USSD screens: from the repo root, with the backend's requirements installed, `python docs/ux/evaluation/scripts/ussd_render.py backend`. The output matches the appendix of the heuristic review.
3. Screenshots and axe: `cd frontend && npm ci && npm run dev -- --port 5198 --strictPort`, then in a folder with `npm i playwright-core axe-core` and a copy of `docs/ux/evaluation/scripts/review.mjs`, run `node review.mjs out`. It should print `ok` and write `axe-raw.json` with no violations.
