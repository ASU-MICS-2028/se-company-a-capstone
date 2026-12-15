# Sprint 4 backlog (7–10 Dec 2026)

**Written:** Sat 5 Dec 2026, by Joseph Etse (Scrum Master), before planning. The team confirms or changes it on WhatsApp on Sun 6 Dec; the outcome is recorded here.

**Sprint goal:** Thursday's demo runs on the real backend. A patient joins by web or USSD and sees a predicted wait, staff call them from the board, the "come now" text goes out, and the board survives a network cut and catches up. The Milestone 2 docs (requirements, diagrams, personas and wireframes) are in the repo.

**Why this goal:** Milestone 2 is Thu 10 Dec and covers architecture, UX and the core demo. Sprint 3 wrote most of the code but merged almost none of it ([review](sprint-3-review-and-retro.md)). This sprint is about getting it onto `main` and filling the gaps the demo needs, not starting new work.

**Product Owner:** Dr. Adjepon-Yamoah, who has given the team full authority; the team ranks and accepts its own work.
**Scrum Master:** Joseph Etse

Points use the same Fibonacci scale: 1 is a few hours and 8 is most of a week for one person. Items carried over from Sprint 3 are **re-estimated by the work left**, not their original size.

## Committed

In priority order. If time runs short, cut from the bottom.

| # | Item | Issue / PR | Owner | Pts | Done when | Due |
|---|---|---|---|---|---|---|
| 1 | Own AI-use rows, then the backend chain merges | #62, #70, #80, #81, #82 | Eric | 1 | All five merged | Sun 6 |
| 2 | Offline board stack merged | #77, #78, #83, #84 | Kobina | 1 | All four merged | Mon 7 |
| 3 | Requirements merged | #86 | Liza | 1 | Liza's review pushed, #86 merged | Sun 6 |
| 4 | Research question decided | #79 | Micheal | 1 | Micheal approves or changes it, #79 merged | Sun 6 |
| 5 | Board on the real backend | #18 | Kobina | 5 | The staff board reads and writes the real API; the mock is only for tests | Tue 8 |
| 6 | Offline rules in the backend: `occurredAt`, "call this ticket", device-made walk-ins (`B-901`+), the 900 ceiling, `pending` and the text hold, `ticket-conflict` and `day-closed` | #76 | Joseph | 5 | Merged with tests for each rule in contract v0.2.1 | Wed 9 (starts after item 1) |
| 7 | USSD join and check ticket (sandbox) | #53 | Eric | 5 | A session in the Africa's Talking simulator issues a ticket and shows it | Wed 9 |
| 8 | Outbox, worker and "come now" SMS (sandbox) | #52 | Henry | 5 | One text is sent exactly once in the sandbox, with a test | Wed 9 |
| 9 | Diagrams for Milestone 2: use case, sequence (join to call), ticket state, deployment, C4 level 3 | #85 | Eric | 5 | Merged under `docs/architecture/` | Tue 8 |
| 10 | Personas (two or more, one with an accessibility need) and wireframes taken from the built screens | #6 | Liza | 5 | Merged under `docs/ux/` | Tue 8 |
| 11 | Usability test: five campus users on the built screens, with SUS | #30 | Micheal | 3 | Results merged under `docs/ux/` | Wed 9 |
| 12 | Demo script, and a rehearsal with the whole team | #16 | Joseph | 1 | Script merged; one full rehearsal on Wed 9 evening | Wed 9 |

**Committed total: 38 points.** That is more than the 25 the Sprint 3 retro proposed, because the Milestone 2 docs (items 9 and 10) can't move. Items 1–4 are only 4 points: the work is done and needs one step each. The new work is items 5–11.

| Owner | Committed points |
|---|---|
| Eric | 11 |
| Kobina | 6 |
| Henry | 5 |
| Liza | 6 |
| Micheal | 4 |
| Joseph | 6 |

**Moved off Eric:** the backend offline rules (#76) go to Joseph and the SMS outbox (#52) to Henry. Eric keeps USSD and the diagrams.

## Stretch (only once every committed item is done or blocked)

| Item | Issue | Owner | Pts |
|---|---|---|---|
| Baselines: the two M/M/c fixes, rebase, own AI-use rows | #72 | Henry | 2 |
| Experiment harness: Playwright, Toxiproxy, ablation settings | #92 | Kobina | 3 |
| Experiment oracle checks | #92 | Joseph | 3 |
| Network probes: MTN (Joseph) and Telecel (Micheal), one working day each | #92 | Joseph, Micheal | 2 |
| Paper: ACM template, outline, related work | #13 | Micheal | 3 |
| Role-based staff login with seeded accounts | #91 | Eric | 5 |
| Sample CSV from the generator | #9 | Henry | 1 |

## After the demo (11–18 Dec, not this sprint)

- **Experiment runs:** Fri 11 to Sat 12. Analysis: Sun 13 (Henry). Paper draft: Mon 14. The [experiment plan](../quality/offline-board-experiment.md) dates move back by three days.
- Gradient-boosting model and the paper's predictor section (#9).
- Service status (#54), ethics and the AI-use declaration (#14), the ASERC talk (#16).

## Demo script (Thu 10 Dec), with a fallback for each step

| Step | Shows | Fallback if it fails |
|---|---|---|
| 1 | A patient joins on the web page and gets `B-001`, a position and a predicted wait range | — (merged in #81, #82) |
| 2 | A second patient joins by USSD in the Africa's Talking simulator | Show the USSD flow on the API docs page |
| 3 | The staff board shows both. Staff call the next patient | — |
| 4 | The "come now" text appears in the sandbox | Show the message in the outbox table |
| 5 | Cut the network. The board keeps working, takes a desk walk-in (`B-901`), calls and marks seen. Reconnect: it catches up, and a patient who cancelled by USSD during the cut is listed as a conflict | Run the same steps against the mock |
| 6 | The docs: requirements, diagrams, wireframes, test plan, availability and the load test | — |

## Risks

- **Item 1 gates items 5 and 6.** If Eric's rows aren't in by Sun 6, Joseph can't start #76 and the offline demo slips. The check is Monday's stand-up.
- **Henry has had no commit since 28 Nov.** If #52 has no PR by Tue 8 at noon, Joseph takes it, and step 4 uses its fallback.
- **The sandbox needs an Africa's Talking account and API key.** The key goes in the deploy settings, never the repository. Eric and Henry confirm on Sun 6 who holds the account.
- **The board on the real backend (#18) is new integration work.** Kobina says by Mon 7 whether Tue 8 holds.

## Ceremonies

| Event | When | Who |
|---|---|---|
| Planning | Sun 6 Dec, on WhatsApp: the team confirms or changes this backlog | Whole team |
| Daily stand-up | By 10:00 every day in the WhatsApp group: done, next, blocked | Whole team |
| Rehearsal | Wed 9 Dec evening, the full demo script | Whole team |
| Review | Thu 10 Dec: the Milestone 2 demo | Whole team |
| Retrospective | Thu 10 Dec evening or Fri 11, on WhatsApp. Joseph writes it up in `sprint-4-review-and-retro.md` | Whole team |

## Burndown

Chart: [sprint-4.svg](burndown/sprint-4.svg), drawn by [burndown.py](burndown/burndown.py). Committed points are 38, so the ideal line drops 9.5 points a day over four days. Joseph reruns the script every evening.

| Day | Date | Ideal | Actual |
|---|---|---|---|
| 1 | Mon 7 Dec | 28.5 | 20 |
| 2 | Tue 8 Dec | 19 | 20 |
| 3 | Wed 9 Dec | 9.5 | 15 |
| 4 | Thu 10 Dec | 0 | 15 |
