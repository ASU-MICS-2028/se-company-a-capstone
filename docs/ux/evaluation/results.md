# User tests and SUS: results

Part of the usability evaluation for [#30](https://github.com/ASU-MICS-2028/se-company-a-capstone/issues/30). Run by Joseph Etse in the early hours of 17 Dec 2026 (Ghana time), on the live demo site and the class's shared USSD code `*920*260#`.

These are three real people. The [100 scripted personas](../../../experiment/simulated-users/) are a different thing: they are simulated, and none of their numbers appear here.

## Method

A short version of the [protocol](user-test-protocol.md), cut to fit the deadline: three tasks instead of five, about 15 minutes a person.

| Task | Read to the participant | Side |
|---|---|---|
| 1. Join the queue | "You need to see the doctor at this clinic today. You live about an hour away. Join the queue using your phone." | Patient |
| 2. Find when to leave and how many are ahead | "When should you leave home? How many people are ahead of you?" | Patient |
| 3. Check in, call next, mark done | "You are the nurse. A patient has arrived: check them in, call the next patient and mark them done." | Staff board |

Each participant chose USSD or the web for tasks 1 and 2, then used the staff board for task 3. The facilitator watched without helping and wrote down whether each task was done alone, with help or not done, how many minutes it took, and a short note. Then the participant answered the ten SUS statements (Brooke, 1996), each from 1 (strongly disagree) to 5 (strongly agree). Answers were typed into a one-page form that scores SUS the standard way: odd items minus 1, 5 minus even items, the sum times 2.5.

Left out from the full protocol: cancelling by USSD, finding a lost ticket on the web, and the offline walk-in. No audio, no photos, no names, no phone numbers. Everyone said yes to the consent line.

## Participants

| | Joined using | Age group |
|---|---|---|
| P1 | Web on a smartphone | Under 25 |
| P2 | USSD on a phone (`*920*260#`) | 25 to 39 |
| P3 | Web on a laptop | Under 25 |

None is a nurse or OPD staff member, so task 3 tells us whether a newcomer can work the board, not whether it fits a real desk. Some participants joined with the facilitator's phone number and one with a different number.

## Task results

| | Task 1: join | Task 2: when to leave | Task 3: staff board |
|---|---|---|---|
| P1 | Done alone, 1 min. "it was straightforward" | Done alone, 2 min | Done alone, 2 min. "it takes some time to get used to" |
| P2 | Done alone, 1 min. "simple" | Done alone, 2 min. "Had to dial the code again to get the full time" | Done alone, 3 min. "fairly intuitive. simple once you get used to it" |
| P3 | Done alone, 1 min | Done alone, 1 min | Not done: P3 was in a hurry and left before it |

8 of 9 tasks were done alone. Nobody needed help on any task they tried.

## SUS scores

| | Item answers (1 to 10) | SUS |
|---|---|---|
| P1 | 3, 1, 4, 1, 4, 1, 4, 1, 2, 1 | 80 |
| P2 | 4, 1, 5, 1, 5, 1, 5, 1, 5, 1 | 97.5 |
| P3 | 3, 1, 4, 2, 3, 1, 4, 1, 3, 2 | 75 |

**Mean 84.2, range 75 to 97.5.** All three are above 68, the commonly quoted average (Sauro, 2011). With three people this is a rough sign, not a measure: one more participant could move the mean a lot, and we don't compare USSD with the web on numbers this small.

P3 answered SUS without doing task 3, so P3's score is about the web join and the ticket page only.

The lowest single answer was P1's 2 on item 9 ("I felt very confident using the system").

## Problems found

| Problem | Who | What we did |
|---|---|---|
| **No "come now" text for patients who chose "under 15 min".** The learned wait model never predicts less than about 23 minutes for the first in line, so a patient who lives under 15 minutes away was never told to come. Tickets 3 to 6 on the live site that night got no text; the 15 to 30 and 30 to 60 tickets did. P3: "I did not receive any notifications." | P3, and others who chose under 15 min | Fixed in [#178](https://github.com/ASU-MICS-2028/se-company-a-capstone/pull/178): the patient next in line always gets the text. [Decision](../../../decisions/2026-12-17-next-in-line-always-gets-the-come-now-text.md). Deployed the same night |
| **Sharing one number blocked a second join.** The rule is one active ticket per phone number per day, so testers who used the facilitator's number couldn't get a new ticket. | Testers on a shared number | Kept: the rule stops one person holding many places. A test-set-up problem, not a product fault. Next time, one number per participant |
| **USSD: dialled again to see the full time.** P2 had to dial the code again to get the full time. | P2 | Matches expert finding [F02](heuristic-review.md) (the ticket and leave time are only on the closing screen). Deferred: the end screen already tells the patient they will get an SMS, and "Check my ticket" shows it again. A text on joining would cost one more SMS per patient |
| **The staff board takes a little learning.** P1 and P2 both said it is simple "once you get used to it". | P1, P2 | No change. Both finished task 3 alone in 2 to 3 minutes |

## Design review by one person

Before the SUS sessions, one more person went through the whole platform looking only at the design: the colours, how things are arranged on each screen and how the screens fit together. They passed their comments to Joseph Etse. This was an informal review: no checklist, no severity ratings and no SUS, and the comments themselves were not written into the repo.

Most of the design changes made in the last two days came from those comments:

| PR | What changed |
|---|---|
| [#162](https://github.com/ASU-MICS-2028/se-company-a-capstone/pull/162) | The staff board and sign-in page match the Figma design, with a phone layout |
| [#163](https://github.com/ASU-MICS-2028/se-company-a-capstone/pull/163) | A Back button on every page, and a Twɛn loading mark |
| [#164](https://github.com/ASU-MICS-2028/se-company-a-capstone/pull/164) | A clearer start page with one card for patients and one for staff |
| [#166](https://github.com/ASU-MICS-2028/se-company-a-capstone/pull/166) | Every screen fits narrow Android phones, and the sign-in page is shorter on phones |

So the three SUS participants used the design after these changes.

## Against the issue's "done when"

| From #30 | Status |
|---|---|
| 3 to 5 user tests with SUS; at least one on a button phone or USSD | **Done**, 3 people; P2 used USSD on a phone. Notes per task, not a full think-aloud |
| Problems logged and fixed or deferred | **Done** for the problems above |

## Limits

- **The design review was informal.** One person, no written list of comments, so we can't count how many problems they found or rate them.
- **Three people**, found by convenience, two of them under 25. None is a nurse. P2 used USSD, but we didn't record whether that phone was a button phone.
- **Three tasks, not five.** Cancelling, finding a lost ticket and working offline were not tested with users.
- **One facilitator**, who is also on the team, took the notes. Participants may have been kind to us.
- **Late at night on the live site**, with no other patients, so the queue was short and the waits were not like a real morning.

## References

- Brooke, J. (1996). SUS: a "quick and dirty" usability scale. In *Usability Evaluation in Industry*, 189-194. Taylor and Francis.
- Sauro, J. (2011). *A Practical Guide to the System Usability Scale.* Measuring Usability LLC.
