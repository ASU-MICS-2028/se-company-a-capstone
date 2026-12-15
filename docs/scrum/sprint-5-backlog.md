# Sprint 5 backlog (11–18 Dec 2026)

> **Written on 15 Dec, not at planning.** No backlog was recorded at the start of Sprint 5. This file reconstructs what was planned from the work in flight on 15 Dec (merged and open PRs, open issues), the "after the demo" list in [sprint-4-backlog.md](sprint-4-backlog.md) and the 18 Dec deadline. The points are estimates made on 15 Dec, not a team vote. Joseph to confirm them with the team.

**Sprint goal:** the final deliverables for Fri 18 Dec: the offline board experiment and its analysis, the wait-time model, Twɛn deployed with the class's shared USSD code, the paper, the ASERC talk, and the ethics and AI-use declaration.

**Why this goal:** Milestone 3 (the final presentation and ASERC) is due on 18 Dec. This is the last sprint, so anything not done by then is not in the submission.

**Product Owner:** Dr. Adjepon-Yamoah, who has given the team full authority; the team ranks and accepts its own work.
**Scrum Master:** Joseph Etse

Points use the same Fibonacci scale: 1 is a few hours and 8 is most of a week for one person.

Some of this sprint's work was taken over by the Scrum Master with AI help (Claude Code), because the team was out of time: the request timeout (#126, issue assigned to Kobina), the experiment analysis (#129, planned for Henry in the Sprint 4 backlog), the wait-time model (#130, #9 is assigned to Henry and Micheal) and the shared USSD route (#123, #120 is assigned to Eric). Each PR's `changes/` file says what the AI did. On 15 Dec the paper (#13) also moved to Joseph, and Micheal became its reviewer.

## Committed

| # | Item | Issue / PR | Owner | Pts | Done when | State on 15 Dec |
|---|---|---|---|---|---|---|
| 1 | Patient ticket shows place in line; Twi switch hidden | #122 | Kobina | 1 | #122 merged | **Done** 11 Dec 22:00 |
| 2 | Board requests give up after 10 s | #124, #126 | Joseph | 1 | #126 merged with tests | **Done** 13 Dec 05:37 |
| 3 | Experiment round 1: runs and raw results | #13, #125 | Joseph | 3 | #125 merged | **Done** 13 Dec 03:05 |
| 4 | Experiment: the outage run and its reference run tap the same tickets | #13, #127 | Joseph | 1 | #127 merged | **Done** 13 Dec 05:38 |
| 5 | Experiment round 2: with the timeout and fixed tickets | #13, #128 | Joseph | 2 | #128 merged | **Done** 13 Dec 05:38 |
| 6 | Experiment round 3 | #13 | Joseph | 2 | Its results PR merged | Running; no PR opened yet |
| 7 | Experiment analysis: tables, bounds, figures, `RESULTS.md` | #13, #129 | Joseph | 3 | #129 merged | **Done** 15 Dec 01:57 |
| 8 | Wait-time model: realistic generator, quantile ranges, real-data check, model card | #9, #130 | Joseph | 5 | #130 merged | **Done** 15 Dec 01:58. Not wired into the backend |
| 9 | Deploy files and runbook for one cloud VM | #113, #117 | Eric | 3 | #117 merged | **Done** 14 Dec 18:42 |
| 10 | Twɛn runs on the VM at a public HTTPS address | #113 | Eric | 2 | The last required box of #113 ticked | Not done; needs Eric's Azure for Students sign-up |
| 11 | The USSD menu answers the shared code `*920*260#` | #120, #123 | Joseph | 3 | #123 merged with tests | **Done** 14 Dec 18:43 |
| 12 | A real phone dials `*920*260#` and joins; the ticket shows on the board | #120 | Eric | 2 | Route registered at the shared gateway, pointing at the VM; a dial from a team phone works | Not done; needs item 10 |
| 13 | Paper: full draft, then final. Drafted with AI help (allowed by the lecturer on 14 Dec), then checked and reworded by the team | #13 | Joseph (Micheal reviews) | 8 | The paper is in `paper/` and submitted | Not in the repo yet: `paper/` holds only `references.bib` |
| 14 | ASERC talk: slides, recorded backup demo, practice run on 17 Dec | #16 | Micheal | 5 | Every box in #16 ticked | Not started on GitHub |
| 15 | Ethics, social impact and the AI-use declaration | #14 | Kobina | 3 | Every box in #14 ticked | Not started on GitHub |
| 16 | Scrum records: Sprint 4 review and retro, this backlog, burndowns | #15 | Joseph | 2 | This PR merged | PR open |
| 17 | Close the stale issues #2, #3, #11 and #17 | #2, #3, #11, #17 | Joseph | 1 | All four closed with a reason | **Done** 15 Dec 07:20 |

**Committed total: 47 points. Done by 15 Dec: 23** (items 1–5, 7–9, 11 and 17).

| Owner | Committed points | Done by 15 Dec |
|---|---|---|
| Joseph | 31 | 19 |
| Micheal | 5 | 0 |
| Eric | 7 | 3 |
| Kobina | 4 | 1 |
| Henry | 0 | 0 |
| Liza | 0 | 0 |

Not committed this sprint: service status (#54), role-based login (#91) and wiring the learned model into the backend.

## Risks

- Items 10 and 12 hang on one sign-up. If the VM isn't up by Wed 16, the demo uses `scripts/ussd.sh` again, as on 10 Dec.
- The paper (item 13) is the biggest item and has no text in the repo three days before the deadline.
- CI fails in the first half hour after midnight UTC (see the [Sprint 4 retro](sprint-4-review-and-retro.md)). A late-night PR on 17 Dec could look broken when it isn't.

## Ceremonies

| Event | When | Who |
|---|---|---|
| Daily stand-up | By 10:00 every day in the WhatsApp group: done, next, blocked | Whole team |
| Practice run | Thu 17 Dec, the full talk and demo with Q&A | Whole team |
| Review | Fri 18 Dec: the final presentation and ASERC | Whole team |
| Retrospective | After 18 Dec, on WhatsApp. Joseph writes it up in `sprint-5-review-and-retro.md` | Whole team |

## Burndown

Chart: [sprint-5.svg](burndown/sprint-5.svg), drawn by [burndown.py](burndown/burndown.py). Committed points are 47, so the ideal line drops 5.9 points a day over eight days.

| Day | Date | Ideal | Actual |
|---|---|---|---|
| 1 | Fri 11 Dec | 41.1 | 46 |
| 2 | Sat 12 Dec | 35.3 | 46 |
| 3 | Sun 13 Dec | 29.4 | 39 |
| 4 | Mon 14 Dec | 23.5 | 33 |
| 5 | Tue 15 Dec | 17.6 | 24 |
| 6 | Wed 16 Dec | 11.8 | |
| 7 | Thu 17 Dec | 5.9 | |
| 8 | Fri 18 Dec | 0 | |
