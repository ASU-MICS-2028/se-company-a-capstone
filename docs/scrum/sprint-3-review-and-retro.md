# Sprint 3 review and retrospective (30 Nov–6 Dec 2026)

**Written:** Sat 5 Dec 2026, by Joseph Etse (Scrum Master), from GitHub evidence: merge dates, PR reviews and commits. Updated Sun 6 Dec at the close, after everything merged that day. The sprint ends Sun 6 Dec at 23:59; anything else merged before then is added at the close.
**Review:** team-only, as in every sprint so far. Our instructor, the PO, has given the team full authority over its work, so the team accepts its own work at the review. "Done" means the item's Done-when is met in the repo.
**Retrospective:** run on WhatsApp, like Sprint 1's. The "went well / didn't / actions" below come from the evidence. Each person's own answers go under "Team input" once they reply.

**Sprint goal:** a thin slice working end to end on the real backend: a ticket joined by USSD or web reaches the staff board, the board keeps working offline, a "come now" SMS goes out through the outbox, and each ticket shows a predicted wait. In parallel, finish the requirements and the design artifacts the docs package needs.
**Goal met?** **Partly.** By the evening of 6 Dec the slice was on `main` except the "come now" text: data model, tickets and the state machine, web join, USSD join (#105), the predictor port, the offline rules and the offline board, and the board on the real backend (#97, a Sprint 4 item). The outbox and SMS (#52) are not started. Of the design artifacts, the requirements, personas, user flows, low-fi wireframes, competitor review and diagrams are merged; hi-fi designs are not.

## Committed items

| # | Item | Owner | Pts | Result on 6 Dec | Evidence |
|---|---|---|---|---|---|
| 1 | Data model | Eric | 3 | **Done** 6 Dec | #62, merged after the person-checked rule was dropped (#98) |
| 2 | Tickets, queue, state machine, midnight close | Eric | 5 | **Done** 6 Dec | #70 |
| 3 | Contract v0.2.1, offline additions | Eric | 2 | **Done** 6 Dec | #80 |
| 4 | Merge after an outage (backend) | Eric | 5 | **Done** 6 Dec | #95, built by Joseph: replayed taps go through the existing endpoints with `occurredAt`, idempotency keys and conflict answers, so no separate replay endpoint was needed. 176 tests pass |
| 5 | Web join and ticket status | Eric | 3 | **Done** 6 Dec | #81 |
| 6 | Predictor port | Eric | 3 | **Done** 6 Dec | #82 |
| 7 | Outbox, worker and SMS | Eric | 5 | Not done | Not started |
| 8 | USSD callback and menu | Eric | 5 | **Done** 6 Dec | #105: join, check and cancel; the callback needs the path secret |
| 9 | All diagrams | Eric | 8 | **Done** 6 Dec | #106: use case, sequences, states, data flow, deployment, C4 level 3 |
| 10 | Naive and M/M/c baselines | Henry | 5 | **Done** 5 Dec | #72. Henry pushed the two M/M/c fixes, the rebase and his AI-use rows on 5 Dec; re-reviewed and merged the same day. M/M/c MAE 8.3 min, naive 8.4 |
| 11 | Sample CSV from the generator | Henry | 1 | Not done | Not started |
| 12 | Offline board plan | Kobina | 2 | **Done** 6 Dec | #77 |
| 13 | Offline board, step 1: outbox | Kobina | 3 | **Done** 6 Dec | #78 |
| 14 | Offline board, step 2: opens offline | Kobina | 3 | **Done** 6 Dec | #83 |
| 15 | Offline board, step 3: walk-ins offline | Kobina | 3 | **Done** 6 Dec | #84 |
| 16 | Requirements matrix | Liza | 5 | **Done** 6 Dec | #86: 101 requirements and scenarios S1–S9, with Liza's changes |
| 17 | Personas and low-fi wireframes | Liza | 5 | **Done** 6 Dec | Personas and the as-is journey map (#99); user flows and low-fi wireframes (#100) |
| 18 | Hi-fi wireframes | Liza, Kobina | 3 | Not done | Not started |
| 19 | Paper: research question and references | Joseph | 2 | **Done** 6 Dec | #79, rewritten 5 Dec around the offline board study |
| 20 | Test plan mapped to the requirements | Joseph | 5 | **Done** 4 Dec | #90 |
| 21 | Availability and reliability | Joseph | 5 | **Done** 4 Dec | #88, with a measured load test (p95 66 ms) |
| 22 | Scrum records | Joseph | 2 | **Done** 4 Dec | #87 |

Stretch: service status (#54), not started.

### Work that wasn't on the backlog

- Pilot budget (#89, merged 4 Dec).
- Experiment plan for the paper (#92, opened 5 Dec), after a search showed neither public hospital dataset records waits.
- Research question rewritten from simulated "come now" policies to the offline board study (#79), after Micheal raised that the paper rested on simulated data.
- Role-based login issue (#91) and the diagrams issue (#85), from the 3 Dec decisions.
- Re-reviews of #62, #70, #80 and #81 (4 Dec).

## The numbers

| | Points |
|---|---|
| Committed | 83 |
| Done by 6 Dec | **74** (items 1–6, 8–10, 12–17, 19–22) |

- **Velocity: 74 points**, against 21 in Sprint 2. 57 of the 74 merged on the last day, once the person-checked rule was dropped (#98).
- **The commitment was four times Sprint 2's velocity**, and the backlog was written down on day 4. The backlog said so when it was written.
- **Burndown:** [sprint-3.svg](burndown/sprint-3.svg). Flat at 83 from 30 Nov to 3 Dec, then 71 on 4 Dec, 66 on 5 Dec and 9 on 6 Dec. Not done: the outbox and SMS (5), the sample CSV (1) and hi-fi designs (3).
- **Open PRs on 5 Dec: 13**, 12 of them on committed items. Eight can only merge after another PR: #70 after #62, #77 and #78 after #80, #83 after #78, #84 after #83, and #81 and #82 after #70 (they include its commits). By the evening of 6 Dec, #62, #70, #80, #81, #82 and #95 had merged in that order, then Kobina's #77, #78, #83 and #84.
- **PR authors this sprint:** Eric, Kobina and Joseph opened PRs. Henry's PR (#72) dates from Sprint 2; he finished it on 5 Dec. Liza contributed her first review (#86). Micheal's literature search fed #79.

## Sprint 2 actions, checked

| Action | Result |
|---|---|
| Review every non-draft PR within 24 hours, and merge on one approval, not in a batch | Reviews: met, mostly within a day. Merging: not met. #77 and #78 were approved but wait in the merge order behind #80, and #87–#90 merged together at 15:09 on 4 Dec. Liza's question on #86 (3 Dec, 11:55) waited two days for an answer. |
| Each item over 3 points shows a first PR by Wednesday | Not met: 2 of 10 (items 2 and 10, both opened in Sprint 2). |
| Rerun `burndown.py` every evening | Not met: run on 3 and 5 Dec only. |
| Hold the review with the PO | Replaced: the PO has given the team full authority, so reviews stay team-only and the team accepts its own work. |

## What went well

- **The offline board is built and approved.** Kobina split it into four small stacked PRs, each with tests. It is the core of the paper's new experiment.
- **The backend is written and tested.** Data model, queue and state machine, contract v0.2.1, web join and predictor port: 108 tests pass on #70. Eric fixed review findings the same day.
- **Liza's first contribution is substantial.** Her review of the requirements draft added a requirement, a story, a scenarios file for the diagrams, and four decisions.
- **Measuring found a real bug.** The load test for #88 found a 500 when the database is down. It is fixed and verified in #81 (503).
- **The paper's weakness was caught before the draft, not after.** Micheal's challenge on simulated data led to a question we can answer with real measurements.

## What didn't go well

- **Nothing on the demo path reached `main`.** The work exists, but it is held in a chain of PRs. One step that is out of reach (AI-use rows written in the person's own words) stops everything stacked behind it.
- **AI-use rows were drafted in the agent's voice** ("Draft by Claude Code, not yet confirmed by Eric"), against AGENTS.md. They now block 13 points.
- **USSD and SMS are not started**, four days before the demo that needs them.
- **One person holds half the commitment.** Eric has 39 of 83 points and about 12 open issues.
- **The design artifacts slipped again.** Personas and wireframes were in Sprint 2 and Sprint 3, and are still not in the repo.
- **#72 sat idle for seven days** with a review waiting, until Henry pushed the fixes on 5 Dec.
- **The Scrum Master was slow too:** Liza's question waited two days, and the backlog was recorded on day 4.

## Proposed actions for Sprint 4 (7–10 Dec)

Proposed from the evidence. The team confirms or replaces them on WhatsApp; Joseph records the outcome.

| Action | Owner | Check at |
|---|---|---|
| Commit at most 25 points, and only items the 10 Dec demo or the experiment needs | Joseph, at planning | Sun 6 / Mon 7 |
| Write your AI-use row yourself when you open the PR: the agent asks you, you answer. No "draft, not confirmed" rows | Each owner | Every PR review |
| No new PR while you have two unmerged PRs, unless it is on the demo path | Each owner | Daily stand-up |
| Merge a PR as soon as it is approved and the one below it is in. Stack fewer PRs | Joseph | Daily |
| Answer any question to the Scrum Master within 12 hours | Joseph | Daily |
| Daily stand-up in the WhatsApp group by 10:00: done, next, blocked | Everyone | Daily |
| Move work off Eric: Joseph takes the experiment's oracle checks | Joseph, Eric | Planning |

## Team input

*Asked on WhatsApp on 5 Dec. Each person's own words go here, unedited. Kobina replied on 5 Dec; the others are still to come.*

| Person | Went well | Didn't | One change |
|---|---|---|---|
| Eric | | | |
| Kobina | The staff board and patient page are merged, and the board now runs against the real backend (#97), ahead of the Tuesday date. The Playwright and Toxiproxy harness (#96) is ready for review. | My work sat waiting on the backend PRs and on review. #83 and #84 were stuck in draft, and I couldn't test Toxiproxy for real. | Merge the backend stack (#62 to #95) first, in order, and write the AI-use row when the PR is opened. That way work isn't left waiting on other PRs. |
| Henry | | | |
| Micheal | | | |
| Liza | | | |
| Joseph | | | |
