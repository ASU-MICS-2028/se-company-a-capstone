# Sprint 4 review and retrospective (7–10 Dec 2026)

**Written:** Tue 15 Dec 2026, by Joseph Etse (Scrum Master), from GitHub evidence: merge times, issue close times, PR reviews, commits and CI runs. Five days late: the sprint ended on Thu 10 Dec.
**Review:** the Milestone 2 demo on Thu 10 Dec, then this record. As in earlier sprints, the team accepts its own work. "Done" means the item's Done-when in [sprint-4-backlog.md](sprint-4-backlog.md) is met in the repo.
**Retrospective:** not held as a meeting. The "went well / didn't / actions" below are drafted by the Scrum Master from the record, for the team to confirm or change. Each person's own answers go under "Team input" once they reply.

**Sprint goal:** Thursday's demo runs on the real backend. A patient joins by web or USSD and sees a predicted wait, staff call them from the board, the "come now" text goes out, and the board survives a network cut and catches up. The Milestone 2 docs (requirements, diagrams, personas and wireframes) are in the repo.
**Goal met?** **Mostly.** By 9 Dec at 18:22 every step of the [demo script](milestone-2-demo-script.md) had its code on `main`, and the "come now" text went out through Nalo. USSD ran through our local helper (`scripts/ussd.sh`), not the Africa's Talking simulator, because nobody opened an account. Requirements, diagrams, personas and low-fi wireframes are in the repo. The wireframes from the built screens and the usability test are not.

## Committed items

| # | Item | Owner | Pts | Result on 10 Dec | Evidence |
|---|---|---|---|---|---|
| 1 | Backend chain merged | Eric | 1 | **Done** 6 Dec | #62, #70, #80, #81, #82, merged 09:40–09:44 on 6 Dec, the day before the sprint began |
| 2 | Offline board stack merged | Kobina | 1 | **Done** 6 Dec | #77, #78, #83, #84, merged 09:56–10:01 on 6 Dec |
| 3 | Requirements merged | Liza | 1 | **Done** 6 Dec | Liza pushed her review to #86 at 09:13; merged 10:03 |
| 4 | Research question decided | Micheal | 1 | Not shown | #79 merged 6 Dec 10:09, but there is no review or comment from Micheal on it. If he approved it elsewhere, Joseph adds that here and counts the point |
| 5 | Board on the real backend | Kobina | 5 | **Done** 6 Dec | #97 (10:11), then #103 closed #18 at 22:39 with the speed figures |
| 6 | Offline rules in the backend | Joseph | 5 | **Done** 6 Dec | #95 (09:50), with tests for each rule. Eric's data model follow-up #104 merged 22:39. #76 closed 10 Dec by #115 |
| 7 | USSD join and check ticket (sandbox) | Eric | 5 | Not done | The menu merged in #105 (6 Dec 22:39), but no Africa's Talking account was opened, so no simulator session ran. The demo used `scripts/ussd.sh` (#109). The sandbox box moved to #113, then to #120, which now uses the class's shared Nalo code |
| 8 | Outbox, worker and "come now" SMS | Henry, then Joseph | 5 | **Done** 9 Dec | #110, merged 18:22. Henry had no PR by Tue 8 at noon, so Joseph took it, as the backlog's risk list said. It sends through Nalo, not Africa's Talking; a live test text went through on 9 Dec. 9 new tests, 230 passing |
| 9 | Diagrams for Milestone 2 | Eric | 5 | **Done** 6 Dec | #106 (22:39) closed #85 and #48. #115 (10 Dec) brought them in line with the SMS worker |
| 10 | Personas and wireframes taken from the built screens | Liza | 5 | Not done | Personas (#99) and low-fi wireframes (#100) merged on 6 Dec as Sprint 3 work. No wireframes from the built screens are merged; #6 is open |
| 11 | Usability test with SUS | Micheal | 3 | Not done | #30 is open, with no commits or comments |
| 12 | Demo script and a whole-team rehearsal | Joseph | 1 | Partly | Script merged 9 Dec 05:47 (#109). The 9 Dec rehearsal is not recorded on GitHub. Eric's dry run on 10 Dec (comment on #16 at 13:16) led to #119 at 15:02 |

Stretch: the baselines (#72, 5 Dec), the experiment harness (#96, 5 Dec) and the network probe (#94, 6 Dec) were merged before the sprint began. The oracle checks, the paper template, role-based login (#91) and the sample CSV were not done.

### Work that wasn't on the backlog

- Survey closed at 7 responses, final instruments (#111, Liza, merged 10 Dec; #29 closed).
- Old phone numbers and idempotency keys removed by the worker (#114, Eric, 10 Dec; #107 closed).
- Contract test sees every route, and Nalo errors keep no phone number (#118, Eric, 10 Dec; #116 closed).
- Architecture docs catch up with the SMS worker, and the plans for #7, #53 and #76 closed (#115, Eric, 10 Dec).
- The USSD helper refuses to run without a real team phone (#119, Joseph, 10 Dec), after Eric's dry run.
- Knowledge notes from Lectures 16 to 20 (#121, Joseph, 10 Dec).
- Opened on 10 Dec and merged in Sprint 5: deploy files for one cloud VM (#117, Eric) and the patient ticket's place in line (#122, Kobina).

## Milestone 2 demo (Thu 10 Dec)

The demo followed the [script](milestone-2-demo-script.md). What each step had on `main` by then:

| Step | On `main` | Evidence |
|---|---|---|
| 1. Web join | Yes | #81, #82, #97 |
| 2. USSD join | Through the local helper only | #105, #109, #119 |
| 3. Board | Yes | #97, #103 |
| 4. "Come now" text | Yes, through Nalo | #110 |
| 5. Network cut | Yes | #83, #84, #95 |
| 6. Documents | Requirements, diagrams, personas, flows, low-fi wireframes, test plan, availability. Not the wireframes from the built screens or the usability test | #86, #106, #115, #99, #100, #90, #88 |

How the session went and the lecturer's feedback are not on GitHub yet. Joseph adds the feedback here when it comes.

## The numbers

| | Points |
|---|---|
| Committed | 38 |
| Done by 10 Dec | **23** (items 1, 2, 3, 5, 6, 8, 9) |

- Velocity: 23 points, against 74 in Sprint 3 and 21 in Sprint 2.
- 18 of the 23 points were merged on Sun 6 Dec, before the sprint began, as part of the Sprint 3 close. Only item 8 (5 points) landed during 7–10 Dec.
- Nothing merged on Mon 7 or Tue 8 Dec. The first merge of the sprint was #109 on Wed 9 at 05:47.
- Burndown: [sprint-4.svg](burndown/sprint-4.svg). 38 at the start, 20 by the end of Mon 7 (the 6 Dec merges), 20 on Tue 8, 15 on Wed 9 and 15 on Thu 10.
- By owner, done of committed: Kobina 6 of 6, Joseph 5 of 6 plus Henry's item 8, Eric 6 of 11, Liza 1 of 6, Micheal 0 of 4, Henry 0 of 5.
- On GitHub, Henry and Micheal have no commits, PRs or comments since 6 Dec.

## Sprint 3 actions, checked

| Action | Result |
|---|---|
| Commit at most 25 points | Not met: 38, because the Milestone 2 docs couldn't move (the backlog says so). |
| Write your own AI-use row when you open the PR | Met as far as the record shows: no "draft, not confirmed" rows in the `changes/` files dated 9–10 Dec. |
| No new PR while you have two unmerged | Not met as written: Eric opened #114, #115, #117 and #118 within 25 minutes on 10 Dec. Three of them merged that afternoon. |
| Merge a PR as soon as it is approved | Met: #111, #114, #115 and #118 merged within a minute of approval. But Joseph's own PRs (#109, #110, #119, #121) merged with no review. |
| Answer any question to the Scrum Master within 12 hours | Met for the one on record: Eric's question on #16 (10 Dec, 13:16) was answered by #119 at 15:02. |
| Daily stand-up on WhatsApp by 10:00 | Can't be checked from GitHub. |
| Move work off Eric | Done: the offline rules (#95) went to Joseph. The SMS outbox went to Henry, then to Joseph (#110). |

## What went well

*Drafted by the Scrum Master from the record, for the team to confirm.*

- Every demo step had working code on `main` by the evening before the demo, and the "come now" text was tested with a real send on 9 Dec.
- The risk list worked. It said Joseph takes #52 if there was no PR by Tue 8 at noon; he did, and it merged on Wed 9.
- Kobina finished all his committed points, and the board ran on the real backend by 6 Dec, two days before its due date.
- After the demo, Eric tidied up fast: the clean-up job, the contract test fix and the architecture docs all merged on 10 Dec, and the deploy files were ready the same day.
- Approved PRs merged within a minute, unlike Sprint 3's queue.

## What didn't go well

*Drafted by the Scrum Master from the record, for the team to confirm.*

- Nothing merged on the first two days, and only 5 points landed inside the sprint's own dates.
- No USSD session ever went through a real gateway. Nobody opened an Africa's Talking account, so the box moved from #53 to #113 to #120.
- The wireframes from the built screens slipped again: they were in Sprint 2 (#6), Sprint 3 (item 18) and Sprint 4 (item 10). The usability test (#30) was never started.
- Henry and Micheal had no activity on GitHub in the sprint. Their committed items (8 and 11) were either taken over or not done.
- Joseph's four PRs merged with no second reviewer.
- The backend tests fail if CI starts just after midnight UTC. `tests/test_offline.py` failed on the run for #111 (started 10 Dec, 00:19) and again for #129 (15 Dec, 00:35), with 409 answers where 200 was expected. The tests date taps up to about 30 minutes in the past, so in the first half hour of a new day those taps land on the day before, which the backend has closed. No issue is open for it yet.
- This review was written five days after the sprint ended.

## Proposed actions for Sprint 5 (11–18 Dec)

Proposed from the evidence. The team confirms or replaces them on WhatsApp; Joseph records the outcome.

| Action | Owner | Check at |
|---|---|---|
| Open an issue for the midnight test failure and fix the test, so CI doesn't fail on the night before the deadline | Joseph | Wed 16 |
| A teammate reviews every PR from Joseph before it merges (this PR asks Kobina and Henry) | Kobina, Henry | Every PR |
| The VM runs at a public address by Wed 16, so the shared USSD code can be dialled before the practice run | Eric | Wed 16 |
| The paper text is written by the students, from the numbers in `experiment/analysis/RESULTS.md` and `intelligence/RESULTS.md` | Micheal, with the team | Wed 16 |
| Practice run of the ASERC talk with the whole team | Micheal | Thu 17 |

## Team input

*Each person's own words go here, unedited, once they reply.*

| Person | Went well | Didn't | One change |
|---|---|---|---|
| Eric | | | |
| Kobina | | | |
| Henry | | | |
| Micheal | | | |
| Liza | | | |
| Joseph | | | |
