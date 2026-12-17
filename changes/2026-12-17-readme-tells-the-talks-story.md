---
title: The README carries the talk's animations and the final three-round results
date: 2026-12-17
owner: Joseph Etse
contributors: none
issue: "none (the root README; no issue owns it)"
pr: "#167"
ai_used: yes
---

# The README carries the talk's animations and the final three-round results

## What changed

- Twelve short animations from the ASERC talk are in `docs/media/` and fill every empty slot in the README: the hero, the problem, the architecture, the outbox, the test rig, the double diamond, the burndowns, RQ1, RQ2, the wait-time model, the reconnect and the availability model. Each has alt text with the numbers it shows.
- Every "results due 17 Dec" placeholder is filled from `experiment/analysis/RESULTS.md`: all three rounds give 0 of 32,550 taps lost or applied twice (upper bound 9.20 × 10⁻⁵), 0 of 18,346 tickets with a silent difference, all 128 clashes shown and 0 of 307 failing runs (0.010). H4 is supported on the observed share (26 of 26 runs), and at 300 actions 9 of 10 measured runs caught up within 60 s. The network table now uses the full probe: 25,253 checks over 70.1 hours, 98.5% answered, longest cut 3,022 s.
- The survey figures now match the findings: 9 responses (3 patients, 5 staff, 1 administrator), 3 of 5 staff report weekly outages (F11), and all 5 have a desktop and 2 a tablet (F14).
- New note `knowledge/readme-gold-standards.md` names the two class repos to model the README on, and `AGENTS.md` points to it.

## Why

The README still showed the round 1 and 2 numbers and empty slots for animations. It now tells the same story as the talk and the paper.

## Who did what

| Person | Part |
|---|---|
| Joseph Etse | Asked for the change, chose the two model repos and the clips |

## AI use

| Part of the change | Tool | What the AI did |
|---|---|---|
| Animations | Claude Code | Cut the GIFs from the talk's Remotion clips |
| README text, alt text and numbers | Claude Code | Wrote the new text and alt text, and checked every number against `RESULTS.md`, the paper and the last frame of each GIF |
| Knowledge note, AGENTS.md line and this note | Claude Code | Wrote them |

## How to check it

Open the README on the branch on GitHub: every animation should play, and no "results due" line should be left. Compare the RQ1 table with `experiment/analysis/RESULTS.md`, rows "all rounds | all faults".
