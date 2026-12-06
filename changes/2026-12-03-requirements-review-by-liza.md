---
title: Reviewed Joseph's requirements draft, added update texts, a login story and scenarios
date: 2026-12-03
owner: Liza Aikins
contributors: Joseph Etse (wrote the first draft)
issue: "#5"
pr: "#86"
ai_used: yes
---

# Reviewed Joseph's requirements draft, added update texts, a login story and scenarios

## What changed

Joseph Etse wrote the draft of `docs/requirements/` (see `2026-12-03-requirements-matrix-draft.md`). Liza reviewed it: she agreed with most of it, changed it where she disagreed, and added the parts below. Joseph remains the author of the draft; this file covers only Liza's review and additions.

- **New FR31 and US15 (Should):** a patient gets an update text whenever their expected start moves by 15 minutes or more, from any cause, and none after the "come now" text.
- **SEC12 is now a Must:** the purpose notice goes on the web join page and in the first text, not on a USSD screen. US03 and US04 have a criterion for it.
- **New CON15:** phone numbers are removed after 30 days, so the proposal's hashing is dropped.
- **USE03:** USSD joining takes at most three screens; the Twi language screen is pointless under English only, and dropping it is the backend owner's call.
- **Button phones get everything smartphones get:** USE05 now shows the leave-home time on the USSD ticket and "Check my ticket" screens, not only on the web page. US01 and US02 check it.
- **New US16 (Must):** staff log in as their role and do only their role's actions. FR30 was a Must with no story.
- **New `docs/requirements/scenarios.md`:** the 85 requirements grouped into nine scenarios of a clinic day (S1 to S9), each with its stories and a suggested diagram for #7. Every requirement has exactly one home scenario.
- **FR17** was linked to the wrong story (US02, the patient cancelling); it now has none.
- `traceability.md` has a "Resolved on 3 Dec by Liza" list: the "Called" step follows the contract, and USSD stays Must because the online survey could not reach button-phone users.
- Counts: 85 requirements (66 Must, 17 Should, 2 Could) and 15 constraints.
- Four new decisions, all proposed: update texts at 15 minutes, the purpose notice, removing numbers instead of hashing them, and button-phone parity.

## Why

Liza owns #5 and has to defend every requirement at ASERC. The draft's open questions needed her answers, and she wanted to keep the proposal's update texts because they save patients time.

## Who did what

| Person | Part |
|---|---|
| Liza Aikins | Reviewed the draft, answered the open questions, chose to keep update texts as a Should with a 15-minute rule |
| Joseph Etse | Wrote the first draft (see `2026-12-03-requirements-matrix-draft.md`) |

## AI use

| Part of the change | Tool | What the AI did | What a person checked or changed |
|---|---|---|---|
| Review of the draft | Claude Code | Read the three files, recounted the requirements, checked the priority reasons against the contract and the 28 Nov decision, found the USE03, FR17 and count problems, and explained each open question with a suggestion | Liza read the draft, compared the open questions with her answers, and read the new decisions |
| Update texts (FR31, US15, decision) | Claude Code | Estimated how many texts "any change" would send (20 to 40 per patient) from the predictor interface, drafted FR31, US15 and the decision | Liza read the draft, compared the open questions with her answers, and read the new decisions |
| Other edits and decisions | Claude Code | Rewrote SEC12, USE03, USE05 and the traceability rows, added CON15, compared what button-phone and smartphone users get (found the leave-home gap), and drafted the purpose notice, no-hashing and parity decisions from Liza's answers | Liza read the draft, compared the open questions with her answers, and read the new decisions |
| Login story (US16) and scenarios | Claude Code | Wrote US16 for FR30, grouped all 85 requirements into nine scenarios with suggested diagrams, and checked by script that each requirement is in exactly one scenario | Liza read the scenarios and US16 |

## How to check it

- Open `docs/requirements/traceability.md` and read "Resolved on 3 Dec by Liza".
- Count the rows in `requirements-matrix.md`: 85 requirements and 15 constraints. `user-stories.md` has 16 stories.
- In `scenarios.md`, every requirement ID except UST05 appears exactly once.
- Run `python3 scripts/index.py --check` and `python3 -m unittest discover -s tests`. Both pass.
