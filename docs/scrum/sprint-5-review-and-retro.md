# Sprint 5 review and retrospective (11–18 Dec 2026)

**Written:** Thu 17 Dec 2026, just after midnight UTC, by Joseph Etse (Scrum Master), from GitHub evidence: merge times, issue close times, PR reviews and CI runs. The sprint ends on Fri 18 Dec, so this is the record on the day the repo is submitted. The last column of each table says where a result could still change.
**Review:** the final presentation and ASERC on Fri 18 Dec. As in earlier sprints, the team accepts its own work. "Done" means the item's Done-when in [sprint-5-backlog.md](sprint-5-backlog.md) is met in the repo.
**Retrospective:** to be held after 18 Dec on WhatsApp, as the backlog says. The "went well / didn't / actions" below are drafted by the Scrum Master from the record, for the team to confirm or change. Each person's own answers go under "Team input" once they reply.

**Sprint goal:** the final deliverables for Fri 18 Dec: the offline board experiment and its analysis, the wait-time model, Twɛn deployed with the class's shared USSD code, the paper, the ASERC talk, and the ethics and AI-use declaration.
**Goal met?** **Mostly, by 17 Dec.** The experiment (three rounds and the measured cells), its analysis, the wait-time model and the deployment are done. A real phone joined through `*920*260#` on 17 Dec. Kobina's ethics and AI-use text merged on 17 Dec. The paper is in `paper/` but not yet submitted, and the talk's issue (#16) has no ticked boxes.

## Committed items

| # | Item | Owner | Pts | Result on 17 Dec | Evidence |
|---|---|---|---|---|---|
| 1 | Patient ticket shows place in line; Twi switch hidden | Kobina | 1 | **Done** 11 Dec | #122, 22:00 |
| 2 | Board requests give up after 10 s | Joseph | 1 | **Done** 13 Dec | #126, 05:37 |
| 3 | Experiment round 1 | Joseph | 3 | **Done** 13 Dec | #125, 03:05 |
| 4 | Outage run and reference run tap the same tickets | Joseph | 1 | **Done** 13 Dec | #127, 05:38 |
| 5 | Experiment round 2 | Joseph | 2 | **Done** 13 Dec | #128, 05:38 |
| 6 | Experiment round 3 | Joseph | 2 | **Done** 16 Dec | #135, 14:33. The measured cells for H4 followed in #152 (16 Dec, 23:08) |
| 7 | Experiment analysis | Joseph | 3 | **Done** 15 Dec | #129, 01:57 |
| 8 | Wait-time model | Joseph | 5 | **Done** 15 Dec | #130, 01:58. #9 closed 16 Dec. The learned model was then wired into the product (#155, 16 Dec) |
| 9 | Deploy files and runbook | Eric | 3 | **Done** 14 Dec | #117, 18:42 |
| 10 | Twɛn on the VM at a public HTTPS address | Eric | 2 | **Done** 16 Dec | On Google Cloud, not Azure. The box was ticked in #156 (16 Dec, 23:00) and #113 closed on 17 Dec at 00:24. The board now shows #113 assigned to Joseph |
| 11 | The USSD menu answers `*920*260#` | Joseph | 3 | **Done** 14 Dec | #123, 18:43 |
| 12 | A real phone dials `*920*260#` and joins | Eric | 2 | **Done** 17 Dec | Ticket B-001 (channel USSD) joined from Joseph's phone at 00:07 UTC and was checked in, called and marked done on the board (#120, ticked box). The "come now" text for a USSD join is still an open box on #120 |
| 13 | Paper: full draft, then final | Joseph (Micheal reviews) | 8 | Not done | The paper is in `paper/` (#133, #137, #160, #164) and its PDF was rebuilt from the final text (#168, 17 Dec, 00:47), but the Done-when also says "submitted". It is due on 17 Dec |
| 14 | ASERC talk | Micheal | 5 | Not done | #16 is open with no ticked box. The slides exist outside the repo; the practice run is due on 17 Dec |
| 15 | Ethics, social impact and AI use | Kobina | 3 | **Done** 17 Dec | Kobina's draft merged in #142 (16 Dec, 18:57) and his final text in #161 (17 Dec, 00:47), which closed #14. The three boxes in #14's description were left unticked |
| 16 | Scrum records: Sprint 4 review and retro, Sprint 5 backlog, burndowns | Joseph | 2 | **Done** 15 Dec | #131, 07:37. The backlog called it "PR open" because it was written inside that PR |
| 17 | Close the stale issues #2, #3, #11 and #17 | Joseph | 1 | **Done** 15 Dec | Closed at 07:20 |

### Work that wasn't on the backlog

43 PRs merged between 11 and 17 Dec (to 00:50 UTC): Joseph 32, Kobina 6, Eric 2, Henry 2, Liza 1. Those not counted above:

- Texts and the shared gateway: the "come now" texts go through the class's shared gateway (#134, 15 Dec), and its error log keeps no phone number (#141, Eric, 16 Dec; #140 closed).
- Staff sign in with a role account, and set whether the prescriber is in today (#139, 16 Dec). This closed #91 and #54, which the backlog had left out of the sprint.
- Liza's hi-fi design brought into the product and the Figma file (#138, #143, #158, #162), the accessibility checks (#145 and #146 by Kobina, #147 by Liza, #149, #150), a clearer start page (#164), a back button and loading mark (#163), and every screen fitting narrow Android phones (#166, 17 Dec).
- Henry's M/M/c baseline with Erlang B for the first in line (#144, 16 Dec).
- Twɛn as an iPhone app and an Android app, both shells around the live site (#153, #159).
- Usability: expert heuristic review, cognitive walkthrough and accessibility check (#151, 17 Dec). The user tests with SUS (#30) were not run.
- The survey count corrected to 9 responses (#157), the final README (#148) and Henry's animation for it (#165).
- The midnight test failure (#132, 15 Dec) and plan boxes ticked (#156).
- Henry emailed the Technion SEE Center about the bank data (#136, closed 17 Dec).

## The review (Fri 18 Dec)

Not held yet. The review is the final presentation and ASERC. The live demo runs at <https://34.155.161.246.sslip.io>. Joseph adds how it went and the lecturer's feedback here afterwards.

## The numbers

| | Points |
|---|---|
| Committed | 47 |
| Done by 17 Dec | **34** (items 1–12 and 15–17) |
| Still open on 17 Dec | 13 (paper 8, talk 5) |

- Velocity so far: 34 points, against 23 in Sprint 4, 74 in Sprint 3 and 21 in Sprint 2. It reaches 47 if the paper is submitted and #16's boxes are ticked.
- The backlog counted 23 points done by 15 Dec. Item 16 met its Done-when the same morning, when #131 merged at 07:37, so the burndown now counts 25 by the end of 15 Dec.
- Burndown: [sprint-5.svg](burndown/sprint-5.svg). 47 at the start, 46 at the end of Fri 11 and Sat 12, 39 on Sun 13, 33 on Mon 14, 22 on Tue 15, 18 on Wed 16 and 13 on Thu 17 (at 00:50 UTC).
- By owner, done of committed: Joseph 23 of 31, Eric 7 of 7, Kobina 4 of 4, Micheal 0 of 5. Henry and Liza had no committed points. Eric's items 10 and 12 were finished by Joseph: the VM went up on Google Cloud, and the dial came from Joseph's phone.
- Of the 43 PRs merged, 32 were Joseph's. Most of the sprint's work ran through one person with AI help, as the backlog said it would.

## Sprint 4 actions, checked

| Action | Result |
|---|---|
| Open an issue for the midnight test failure and fix the test, by Wed 16 | Partly met. #132 (15 Dec) made the offline tests skip near midnight, with no issue opened. On 17 Dec CI still failed between 00:23 and 00:33 UTC on #161, #165, #166 and #167, in three other tests in `tests/test_offline.py` that date taps up to 30 minutes in the past. Re-running after the window passes |
| A teammate reviews every PR from Joseph before it merges | Not met. 3 of Joseph's 30 PRs merged by 00:46 on 17 Dec have an approval (#132 and #134 by Eric, #148 by Liza) and one has a comment (#139 by Eric) |
| The VM runs at a public address by Wed 16 | Met. Live on 16 Dec on Google Cloud; the address went into the README at 22:25 that day |
| The paper text is written by the students, from the numbers in the two `RESULTS.md` files | Changed. On 14 Dec the lecturer allowed drafting the paper with AI, if the team checks every fact and rewords it. The paper moved to Joseph on 15 Dec and was drafted with Claude Code (#133, #137, #160). Micheal is its reviewer; there is no review from him on those PRs on GitHub |
| Practice run of the ASERC talk with the whole team on Thu 17 | Can't be checked yet: it is due later today |
| Daily stand-up on WhatsApp by 10:00 | Can't be checked from GitHub |

## What went well

*Drafted by the Scrum Master from the record, for the team to confirm.*

- The experiment ran in full: three rounds plus the measured cells, 32,550 taps with none lost or applied twice, and every number in the paper comes from `experiment/analysis/RESULTS.md`.
- Twɛn is live at a public HTTPS address, and a real phone joined through the class's shared USSD code, the step that had moved from #53 to #113 to #120.
- The learned wait-time model runs in the product (#155), which the backlog had listed as not wired in.
- Everyone except Micheal merged work in the sprint: Kobina 6 PRs, Eric 2, Henry 2 and Liza 1.
- The hi-fi design (#6), which had slipped since Sprint 2, is now in the product.

## What didn't go well

*Drafted by the Scrum Master from the record, for the team to confirm.*

- Most of the work went through one person: 32 of 43 merged PRs, and 23 of the 34 points done.
- Joseph's PRs merged with almost no second reviewer, again.
- 28 of the 43 PRs merged in about three hours, from 16 Dec 21:49 to 17 Dec 00:47, which left no time to review them.
- The user tests with SUS (#30) never ran. The paper and README say so.
- The backlog was written on 15 Dec, four days into the sprint, and its points are estimates made then, not a team vote.
- The midnight CI failure came back on the night of the deadline, as the Sprint 4 retro warned.

## Proposed actions

There is no Sprint 6. These are for the team's next project, to confirm on WhatsApp.

| Action | Owner |
|---|---|
| Write the sprint backlog at planning, with the points the team votes on | Scrum Master |
| No PR merges without one review from someone else, including the Scrum Master's | Whole team |
| Spread the work: nobody holds more than a third of a sprint's points | Whole team |
| Tests use fixed clocks, so CI never depends on the time of day | Whoever writes the test |
| Run user tests with real users as soon as a screen exists, not at the end | UX lead |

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
