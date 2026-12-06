# Sprint 3 backlog (30 Nov–6 Dec 2026)

> **Written on 3 Dec, not at planning.** No backlog was recorded at the start of Sprint 3. This file reconstructs what was planned from the work in flight on 3 Dec (open PRs and issues), the Sprint 3 list in the [scope decision](../../decisions/2026-11-23-cut-scope-to-fit-milestone-2.md), and the commitments Joseph set on 3 Dec. The points are estimates made on 3 Dec, not a team vote — Joseph to confirm them with the team.

**Sprint goal:** a thin slice working end to end on the real backend: a ticket joined by USSD or web reaches the staff board, the board keeps working offline, a "come now" SMS goes out through the outbox, and each ticket shows a predicted wait. In parallel, finish the requirements and the design artifacts the docs package needs.

**Why this goal:** Milestone 2 is on Thu 10 Dec. After this sprint only Sprint 4 (7–10 Dec) remains, for integration and the demo. Hardening and the paper's measurements follow, up to ASERC on 18 Dec.

**Product Owner:** Dr. Adjepon-Yamoah.
**Scrum Master:** Joseph Etse

Points use the same Fibonacci scale as Sprint 2: 1 is a few hours and 8 is most of a week for one person.

## Committed

| # | Item | Issue | Owner | Pts | Done when | State on 3 Dec |
|---|---|---|---|---|---|---|
| 1 | Data model: schema and ERD | #47 | Eric | 3 | PR #62 merged | Draft PR #62 |
| 2 | Tickets, queue and the state machine, with the midnight close | #50 | Eric | 5 | PR #70 merged | Draft PR #70; merges after #62 |
| 3 | Contract v0.2.1: offline staff board additions | #76 | Eric | 2 | PR #80 merged | Draft PR #80 |
| 4 | Merge tickets and actions after an outage (backend) | #76 | Eric | 5 | The replay endpoint is merged with tests | Not started; follows #80 |
| 5 | Web join and ticket status endpoints, rate-limited | #59 | Eric | 3 | PR #81 merged | Draft PR #81 |
| 6 | Predictor port with naive and M/M/c adapters | #51 | Eric | 3 | PR #82 merged | Draft PR #82 |
| 7 | Outbox, worker and SMS through Africa's Talking (sandbox) | #52 | Eric | 5 | One SMS is sent exactly once in the sandbox, with a test | Not started |
| 8 | USSD callback and menu (sandbox) | #53 | Eric | 5 | A USSD session issues a ticket in the sandbox | Not started |
| 9 | All diagrams: use case, sequence, activity, state, component and data flow, deployment, C4 levels 1–3 | #85 | Eric | 8 | Every box in #85 ticked | Issue opened 3 Dec. Target in #85: before 10 Dec, ideally Tue 8 Dec, so it runs into Sprint 4. |
| 10 | Naive and M/M/c baselines scored on simulated days, MAE reported (carried over) | #9 | Henry | 5 | PR #72 merged | PR #72 open since 28 Nov |
| 11 | Sample CSV from the generator (carried over) | #9 | Henry | 1 | A sample CSV is merged | Not started |
| 12 | Offline staff board plan | #10 | Kobina | 2 | PR #77 merged | PR #77 open |
| 13 | Offline board, step 1: save taps and send them on reconnect | #10 | Kobina | 3 | PR #78 merged | PR #78 open |
| 14 | Offline board, step 2: the app opens with no internet | #10 | Kobina | 3 | PR #83 merged | Draft PR #83, stacked on #78 |
| 15 | Offline board, step 3: walk-ins at the desk while offline | #10 | Kobina | 3 | PR #84 merged | Draft PR #84, stacked on #83 |
| 16 | Requirements matrix: functional and non-functional requirements with IDs, user stories with acceptance criteria | #5 | Liza | 5 | The matrix is merged | A draft is being prepared |
| 17 | Personas and low-fi wireframes | #6 | Liza | 5 | Two or more personas (one with an accessibility need) and low-fi wireframes merged | Not started in the repo |
| 18 | Hi-fi wireframes captured from Kobina's built screens | #6 | Liza, with Kobina | 3 | Hi-fi screens merged under `docs/ux/` | Not started |
| 19 | Paper: proposed research question and checked references | #13 | Joseph, from Micheal's literature search | 2 | PR #79 merged | PR #79 open |
| 20 | Test plan mapped to the requirements | #11 | Joseph | 5 | Test plan merged | Not started; needs #5 |
| 21 | Availability and reliability calculations | #12 | Joseph | 5 | Calculations merged | Not started |
| 22 | Scrum records: Sprint 2 review and retro, this backlog, burndowns, board export | #15 | Joseph | 2 | PR #87 merged | Draft PR #87 |

**Committed total: 83 points.** Sprint 2's velocity was 21 ([review](sprint-2-review-and-retro.md)). That makes this commitment about four times what the team delivered last sprint, and Eric holds 39 of the 83 points. Expect items to move to Sprint 4. If the team keeps the commitment, the order above is not the priority order: the PO should rank the items that the 10 Dec demo needs (1–8, 12–15) first.

## Stretch (only if the committed work is done)

| Item | Issue | Owner | Pts |
|---|---|---|---|
| Service status today (Should) | #54 | Eric | 3 |

## Planned elsewhere, but nothing in flight on 3 Dec

- **Gradient-boosting model evaluated offline** against both baselines (#9, Henry). The scope decision lists "the model evaluation" for Sprint 3. It needs item 10 first.
- **Usability evaluation** (#30, Micheal). The [double-diamond decision](../../decisions/2026-11-18-double-diamond-inside-scrum.md) put it in Sprint 3. It needs the hi-fi screens (item 18).
- **Paper outline and 10 related-work sources** (#13, Micheal), not delivered in Sprint 2. Item 19 covers the research question and references only.
- **Cadence decision and closing #3** (Joseph), not delivered in Sprint 2.

Joseph to decide whether each of these joins Sprint 3, moves to Sprint 4, or is dropped.

## Not this sprint

Integration of frontend, backend and model (#18), the ASERC talk (#16), ethics and the AI-use declaration (#14). Sprint 4 (7–10 Dec) and hardening (11–18 Dec).

## Ceremonies

| Event | When | Who |
|---|---|---|
| Planning | Mon 30 Nov — not recorded; this file was written on 3 Dec | Whole team |
| Daily stand-up | 15 minutes every weekday, WhatsApp call or in person | Whole team |
| Review | Sun 6 Dec, or the next class | Demo to the PO |
| Retrospective | After the review. Joseph writes it up in `sprint-3-review-and-retro.md`. | Whole team |

## Burndown

Chart: [sprint-3.svg](burndown/sprint-3.svg), drawn by [burndown.py](burndown/burndown.py). Committed points are 83, so the ideal line drops about 11.9 points a day over seven days.

| Day | Date | Ideal | Actual |
|---|---|---|---|
| 1 | Mon 30 Nov | 71 | 83 |
| 2 | Tue 1 Dec | 59 | 83 |
| 3 | Wed 2 Dec | 47 | 83 |
| 4 | Thu 3 Dec | 36 | 83 |
| 5 | Fri 4 Dec | 24 | 71 |
| 6 | Sat 5 Dec | 12 | 66 |
| 7 | Sun 6 Dec | 0 | 34 |

Nothing committed has merged by 3 Dec. The only merge to `main` since the sprint started is the midnight-close decision (PR #75, 30 Nov 04:50), which supports item 2 but doesn't finish it. An item counts as burned only when its PR is merged.
