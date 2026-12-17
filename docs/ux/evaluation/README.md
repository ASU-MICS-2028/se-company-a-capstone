# Usability evaluation: expert review and user tests

Issue [#30](https://github.com/ASU-MICS-2028/se-company-a-capstone/issues/30) (owner Micheal Boadi). This first round is an **expert review by an AI**, done on 16 Dec 2026 at Joseph Etse's request because the deadline is 17 Dec. A second round, **user tests with three real people and SUS**, was run on 17 Dec 2026: mean SUS 84.2, range 75 to 97.5. See [results.md](results.md). Everything else in this file is the expert review, which had no users.

| File | What it is |
|---|---|
| [heuristic-review.md](heuristic-review.md) | Nielsen's 10 heuristics on the patient web page, the staff board and the USSD menu; 28 rated findings, and every USSD screen |
| [cognitive-walkthrough.md](cognitive-walkthrough.md) | Step-by-step walkthrough of the core tasks for Adwoa, Kwame and Nurse Comfort |
| [accessibility.md](accessibility.md) | axe-core on 17 page states, contrast, target sizes, reflow and zoom |
| [user-test-protocol.md](user-test-protocol.md) | The full plan for 3 to 5 user tests with five tasks and SUS |
| [problem-log.md](problem-log.md) | What happened to each of the 28 findings and the 4 user-test problems: fixed, partly fixed or deferred, with the reason |
| [results.md](results.md) | The user tests as run on 17 Dec: 3 people, 3 tasks, SUS 75, 80 and 97.5, the problems found, and one person's design review that led to PRs #162 to #166 |
| [screens/](screens/) | 26 screenshots used as evidence, all on mock data |
| [scripts/](scripts/) | The Playwright script that took the screenshots and ran axe, and the script that drew the USSD screens |

## Method

| Part | How | Reference |
|---|---|---|
| Heuristic evaluation | One reviewer went through every screen state of the three channels against Nielsen's 10 heuristics and rated each problem 0 to 4 | Nielsen (1994) |
| Cognitive walkthrough | For each step of each persona's core task, the four questions: will they try it, will they notice the action, will they connect it with their goal, will they see progress | Wharton et al. (1994) |
| Automated accessibility | axe-core 4.14.1 (WCAG 2.0 to 2.2 A and AA rules and best practice) through Playwright; target sizes and sideways scrolling measured; contrast calculated from the colour tokens | WCAG 2.2 AA, our ACC01 to ACC10 |

**What was looked at.** `main` at commit `004ba77`, after the flat-design change (#143). The web page and the staff board ran on the in-memory mock API at 390 px and 1440 px, in Ghana time; no backend was used. The USSD screens were drawn by the backend's own functions in `backend/app/ussd_api.py` for a sample ticket, not on a phone.

**Who did it.** Claude Code (an AI) did the whole review. It is not a user, so every rating and every "will the user notice?" answer is a prediction. It played the personas from [personas.md](../personas.md); it has no first-hand knowledge of an OPD desk in Ghana or of reading English menus as a Twi speaker.

## What was done, and what was not

Against the issue's "done when":

| From #30 | Status |
|---|---|
| Team heuristic evaluation of the Figma prototype, each problem rated | **Done by decision.** One AI reviewer on the built screens, not 3 or more teammates on Figma; accepted in its place ([decision](../../../decisions/2026-12-17-the-ai-expert-review-stands-in-for-the-team-heuristic-review.md)) |
| Cognitive walkthrough: join by USSD, check my wait, staff calls next | **Done** (by the AI), and extended: cancel by USSD, walk-in offline, reconnect and conflict, prescriber away |
| 3 to 5 think-aloud user tests with SUS, one on a button phone or USSD simulator | **Done** on 17 Dec: 3 people, one on USSD; see [results.md](results.md) |
| Problems logged as issues, fixed or deferred | **Done.** Every finding and user-test problem has a status in [problem-log.md](problem-log.md): 3 fixed, 2 partly fixed, the rest deferred with a reason |
| Report in `docs/ux/evaluation/` with participants and SUS results | **Done**: the expert part here, participants and SUS in [results.md](results.md) |

## Findings by severity

Nielsen's scale: 4 catastrophe, 3 major, 2 minor, 1 cosmetic.

| Severity | USSD | Web page | Staff board | Total | IDs |
|---|---|---|---|---|---|
| 4 | 0 | 0 | 0 | **0** | |
| 3 | 2 | 2 | 1 | **5** | F01 to F05 |
| 2 | 4 | 2 | 8 | **14** | F06 to F19 (F06 and F11 are counted under USSD but also touch the web page) |
| 1 | 2 | 2 | 5 | **9** | F20 to F28 |
| **Total** | **8** | **6** | **14** | **28** | |

axe-core found **0 violations** at every impact level on all 17 web and board page states. Contrast passes everywhere text carries meaning. Four kinds of target are under the 44 px house rule from #143 (F26). See [accessibility.md](accessibility.md); an automated check covers only part of WCAG, and no screen reader was used.

## Top 5 fixes

In order of value for the effort. None has been made; they are suggestions for the owners.

1. **Ask before a USSD cancel** (F01, severity 3). One extra screen: "Cancel ticket B-047? 1. Yes, cancel 2. No, keep it". Backend, `ussd_api.py`.
2. **Let patients get their ticket back** (F02, F03, F08, severity 3). End the USSD ticket screen with "Dial again and choose 2 to see this", or send one short text on joining. On the web ticket page, add "Bookmark this page" and the USSD code, and fix the not-found page, which points to a text that doesn't exist.
3. **Say only what is really sent** (F04, F06, severity 3 and 2). The web pages promise a ticket text and an update text that aren't sent, and "Leave soon" sits next to "we'll text you when to leave". Copy changes only, in `JoinPage.tsx`, `TicketPage.tsx` and `ussd_api.py`.
4. **A "Find ticket" box on the board** (F05, severity 3). Filter the table by code or the last two phone digits, so a nurse with 50 to 150 patients finds B-047 in one step.
5. **Tidy the board after an outage** (F12, F13, F14, severity 2). Clear the "saved on this laptop" message once it is sent, stop the result message from pushing the board down, and add "Show ticket" to each listed conflict.

## Limits

- **One AI reviewer.** Nielsen's own work shows that one evaluator finds only part of the problems a group of three to five finds. The ratings have not been checked by a person.
- **No users.** Every prediction about Adwoa, Kwame and Comfort comes from the personas, which are themselves partly built on literature, not on our research (no survey respondent had a button phone or a visual impairment).
- **Mock data.** The web page and board ran on the in-memory mock. A few things on screen come from the mock, not the product (for example "By Ama B." in the log, and times that move with the clock); none of the findings rests on them.
- **USSD from code.** The menus were drawn by the code that builds them, not seen on a phone. Session time-outs, how a phone wraps the text and how long the END screen stays were not checked.
- **SMS** wording was read from `backend/app/worker.py`; no text was sent.
- **Accessibility.** axe-core finds only part of WCAG problems. No screen reader, magnifier or switch was used. The board was not checked at narrow widths.
- **Built screens only.** The Figma prototype (#6) was not reviewed.

## References

- Nielsen, J. (1994). Enhancing the explanatory power of usability heuristics. *CHI '94*, 152-158. ACM.
- Nielsen, J. (1994). Heuristic evaluation. In J. Nielsen and R. L. Mack (eds), *Usability Inspection Methods*, 25-62. Wiley.
- Wharton, C., Rieman, J., Lewis, C. and Polson, P. (1994). The cognitive walkthrough method: a practitioner's guide. In *Usability Inspection Methods*, 105-140. Wiley.
- Harte, R. et al. (2017). A human-centered design methodology to enhance the usability, human factors, and user experience of connected health systems: a three-phase methodology. *JMIR Human Factors* 4(1):e8.
- W3C (2023). *Web Content Accessibility Guidelines (WCAG) 2.2.*
- Deque Systems. *axe-core* 4.14.1. https://github.com/dequelabs/axe-core
