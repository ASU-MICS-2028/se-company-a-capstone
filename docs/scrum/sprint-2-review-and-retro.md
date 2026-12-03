# Sprint 2 review and retrospective (23–29 Nov 2026)

**Written:** 3 Dec 2026, by Joseph Etse (Scrum Master), from GitHub evidence: merged PR dates, closed issues and commits on `main`.
**Review:** held by the team without the Product Owner. So far every sprint review and retro has been team-only. The PO has not accepted any Sprint 2 work; "Done" below means the item's Done-when is met in the repo, nothing more. The only dated record from 29 Nov is the scope review, recorded in the [scope decision](../../decisions/2026-11-23-cut-scope-to-fit-milestone-2.md).
**Retrospective:** held by the team, without the PO. Date and attendees: Joseph to confirm. The "went well / didn't / actions" below come from the evidence, not from a team vote.

**Sprint goal:** turn the research into requirements, and get a walking skeleton running end to end (API contract, backend health endpoint, frontend on a mock, wait-time baseline).
**Goal met?** Partly. The contract, the backend `/health`, the frontend on mock data and CI all landed. The requirements (#5) and the wait-time baseline (#9) did not.

## Committed items

Counting rule, from the backlog: an item is done when its Done-when is met, which means its PR is merged. Times are UTC (Ghana time).

| # | Item | Issue | Owner | Pts | Result | Evidence |
|---|---|---|---|---|---|---|
| 1 | Research write-up and synthesis | #29 | Liza | 3 | **Done** 23 Nov | `findings.md` merged in PR #37 (23 Nov), survey results added in PR #69 (30 Nov). Both PRs were written by Joseph. The synthesis was not one session: it was a back-and-forth between Joseph and Micheal. |
| 2 | Personas and as-is journey map | #6 | Liza | 3 | **Not done** | No personas or journey map in the repo, and no PR for #6. |
| 3 | At least 8 user stories with acceptance criteria | #5 | Liza | 5 | **Not done** | No user stories in the repo, and no PR for #5. |
| 4 | Architecture style decision | #7 | Eric | 2 | **Done** 30 Nov, 02:01 | PR #57 (opened 24 Nov, merged after the sprint end). Closed #45. |
| 5 | API contract in OpenAPI | #7 | Eric | 5 | **Done** 24 Nov | v0.1 merged in PR #43 (24 Nov), opened by Joseph as a draft for Eric's review. Eric's v0.2 merged in PR #55 (30 Nov), closing #44. The frontend mock (PR #66) and the predictor interface (PR #56) follow it. |
| 6 | Backend scaffold, `/health` and one test | #8 | Eric | 3 | **Done** 30 Nov, 02:01 | PR #65 (opened 27 Nov). `backend/tests/test_health.py` runs in the `code.yml` CI job. Closed #49. |
| 7 | Synthetic arrival data generator | #9 | Henry | 3 | **Not done** (2 of 3 parts) | Script, tests and README with the assumptions merged in PR #71 (30 Nov, 02:03). The sample CSV the Done-when asks for is not in the repo. |
| 8 | M/M/c baseline, MAE reported | #9 | Henry | 5 | **Not done** | PR #72 (opened 28 Nov) is still open on 3 Dec. |
| 9 | Frontend scaffold with a mock | #10 | Kobina | 3 | **Done** 27 Nov | PR #63 (scaffold) and PR #66 (staff queue on mock data), both 27 Nov. |
| 10 | CI for backend and frontend | #11 | Joseph | 2 | **Done** 23 Nov | PR #41. |
| 11 | Risk register v1 | #11 | Joseph | 2 | **Done** 23 Nov | PR #42. |
| 12 | Paper template, outline, 10 related-work sources | #13 | Micheal | 3 | **Not done** | No paper outline or source list merged. PR #79 (research question and checked references, opened 1 Dec by Joseph, building on Micheal's 1 Dec literature search) is open. |
| 13 | Cadence decision, every issue on the board, #3 closed | #3 | Joseph | 1 | **Not done** | No cadence decision file. #76 and #85 are not on the board. #3 is open. |
| 14 | Proposal feedback copied into #1 | #1 | Joseph | 1 | **Done** 23 Nov | Grade posted on #1 on 23 Nov; #1 closed the same day. |

### Stretch items

| Item | Issue | Result |
|---|---|---|
| Low-fi wireframes | #6 | Not done |
| C4 context and container diagrams | #7 | Done: PR #64, merged 30 Nov 02:02 (part of #48) |
| Act 843 references checked | #14 | Not done |

### Work merged that wasn't on the backlog

- Frontend: staff actions (PR #67) and the patient web page (PR #68), both opened 27 Nov and merged 30 Nov.
- Architecture: the predictor interface (PR #56, closed #46).
- Research and process: interviews P01 and S01 (PR #36), visit photos (PR #38), meeting notes (PR #39), scope decision and its update (PRs #40, #58, #73), the AGENTS.md rule on AI-use checks (PR #74), and the midnight-close decision (PR #75, 30 Nov 04:50).

## The numbers

| | Points |
|---|---|
| Committed | 41 |
| Done by the sprint end (29 Nov, 23:59) | 16 |
| Done including the 30 Nov 02:01–02:05 merges | **21** |
| Not done | 20 (items 2, 3, 7, 8, 12, 13) |

- **Velocity: 21 points**, counting the two committed items whose PRs were opened during the sprint and merged in the batch at 02:00 on 30 Nov. Strictly by the end date it is 16.
- 21 of 41 is 51%. Sprint 2 was the first sprint with estimates, so 41 was a guess.
- Burndown: [sprint-2.svg](burndown/sprint-2.svg). The daily table in the backlog was never filled in, so the chart was rebuilt from merge dates.
- **PR authors:** four of the six members had a PR merged by 30 Nov, up from one in Sprint 1 (risk R3 in the [risk register](../quality/risk-register.md)). Two members opened no PR in Sprint 2.
- **Review wait:** Eric's PRs #55–#57 were opened on 24 Nov and merged on 30 Nov, six days later. Eleven PRs were merged within four minutes, at 02:01–02:05 on 30 Nov.

## Sprint 1 actions, checked

| Action | Result |
|---|---|
| Everyone opens at least one PR by Wed 25 Nov | Not met. By 25 Nov, PRs had come from two members; two more opened their first PRs on 27 and 28 Nov. |
| Record the backlog at planning and update the burndown every evening | Backlog recorded (PR #35, 23 Nov). The burndown table was not updated. |

## What went well

- The engineering skeleton landed: contract v0.2, backend scaffold with `/health` in CI, a frontend with staff actions and a patient page on mock data, and the generator.
- Four members merged code, against one in Sprint 1.
- The research evidence (interviews, survey, literature) is in the repo and fed the scope decision (offline board back to Must, F11).

## What didn't go well

- The Define-stage items (#5 stories, #6 personas) were not delivered, so on 3 Dec there are still no requirements to trace the design, tests and diagrams to. #85 depends on #5.
- PRs waited days for review and then merged in one batch after the sprint end, so the burndown sat flat from 27 to 29 Nov.
- The baseline (#9, item 8) missed the sprint because its PR is stacked on #71, which merged late.
- The burndown was not tracked daily.

## Proposed actions for Sprint 3

Proposed from the evidence. The team should confirm or replace them; Joseph to record the outcome.

| Action | Owner | Check at |
|---|---|---|
| Review every non-draft PR within 24 hours, and merge as soon as it has one approval, not in a batch | Joseph | Each stand-up |
| Each item over 3 points shows a first PR (even a draft) by the Wednesday of the sprint | each owner | Mid-sprint stand-up (Sprint 4: Tue 8 Dec) |
| Rerun `burndown.py` every evening and commit the chart with the Scrum records | Joseph | Daily |
| Hold the review with the PO from Sprint 3 on, because the brief says the PO accepts work at the review ([sprint review](../../knowledge/sprint-review.md)) | Joseph | Sprint 3 review |
