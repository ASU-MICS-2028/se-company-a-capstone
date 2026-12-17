# Problem log: what happened to each finding

Part of the usability evaluation for [#30](https://github.com/ASU-MICS-2028/se-company-a-capstone/issues/30). Owner: Joseph Etse. Checked against the code on `main` on 17 Dec 2026.

F01 to F28 are the expert-review findings in [heuristic-review.md](heuristic-review.md) (severity 3 major, 2 minor, 1 cosmetic; U is USSD, W the web page, S the staff board). U1 to U4 are the problems from the [user tests](results.md). "Fixed" means the fix is on `main`. Everything deferred waits until after the ASERC talk on 18 Dec, for the reason given.

| ID | Severity | Channel | Problem | Status | Evidence or reason |
|---|---|---|---|---|---|
| F01 | 3 | U | USSD cancel has no "are you sure?" | Deferred | Choosing 1 on the check screen still cancels at once (`ussd_api.py`). The web cancel has a confirm step (#176). One more screen needs new tests and a 160-character check |
| F02 | 3 | U | Ticket code and leave time are gone once the last screen closes | Deferred | No text is sent on joining. A text would cost one more SMS per patient, and "Check my ticket" shows the ticket again ([results](results.md), U3) |
| F03 | 3 | W | Web ticket link easy to lose; not-found help pointed to things that don't exist | Partly fixed | #150: the not-found page now gives `*920*260#` and "Check my ticket". Still missing: a "bookmark this page" line on the ticket page ("Open my ticket" is planned after ASERC, [decision](../../../decisions/2026-12-17-accessibility-proposals-two-now-the-rest-after-aserc.md)) |
| F04 | 3 | W | Pages promise texts that are never sent | Fixed | #<PR>: the join page now says "We text this number when it’s time to leave", and the ticket page "This page updates itself, and we’ll text you when it’s time to leave". Only the "come now" text is sent ([decision](../../../decisions/2026-12-17-no-update-texts-for-now.md)) |
| F05 | 3 | S | No way to find a ticket by its code on the board | Deferred | No search box yet. How nurses look up a ticket in a real-sized queue needs a pilot |
| F06 | 2 | U, W | "Leave soon" next to "we'll text you when to leave" | Deferred | Wording unchanged on USSD and web. New words should be tried with patients first |
| F07 | 2 | W | Join page doesn't say whether the doctor is in | Deferred | Needs the clinic's service status in a public endpoint, a contract change |
| F08 | 2 | W | No cancel on the web ticket page | Fixed | #176: "Cancel my ticket" with a confirm step; `POST /web-tickets/{ticketId}/cancel` (contract v0.2.7) |
| F09 | 2 | U | Travel question too long for a reader of short English | Deferred | Unchanged. Shorter wording needs testing with readers of short English |
| F10 | 2 | U | "You may not be seen today" with no next step | Deferred | Unchanged. A copy fix |
| F11 | 2 | U, W | English only | Deferred | Team decision: Twi is a future feature ([decision](../../../decisions/2026-12-03-english-only-twi-is-a-future-feature.md)) |
| F12 | 2 | S | "Saved on this laptop" message stays after reconnecting | Deferred | Cleared only when the next action starts. A small fix |
| F13 | 2 | S | Board jumps when a result message appears | Deferred | No height is kept for the message line. A small fix |
| F14 | 2 | S | Conflict list only offers "Sorted" | Deferred | Which follow-ups nurses need is a question for a pilot |
| F15 | 2 | S | No undo for check in or mark done | Deferred | Touches the outbox and replay rules, so not before the talk |
| F16 | 2 | S | Walk-in form offers Twi texts that don't exist | Deferred | Still shown. A one-line removal |
| F17 | 2 | S | Offline walk-in number easy to miss | Deferred | Still a muted sentence. Needs the paper-chit step tried in a pilot |
| F18 | 2 | S | "Prescriber away" looks like "Prescriber in" | Deferred | Only a dot colour differs. A style fix |
| F19 | 2 | S | "Logged today" names the role account, not the person | Fixed, needs set-up | #175: one account per person (`python -m app.seed account ...`) and "Called by" on the board. Works only if each clinic makes a login per person |
| F20 | 1 | U | "Expected 10:30-11:00" doesn't say expected for what | Deferred | A copy fix |
| F21 | 1 | W | Phone format example shown only after an error | Deferred | A copy fix |
| F22 | 1 | W | "Show this number at the front desk" stays after check-in | Deferred | A small fix |
| F23 | 1 | S | Front-desk message stays after ticking the switch | Deferred | A small fix |
| F24 | 1 | S | "Open in another tab" has no take-over button | Deferred | A rare case |
| F25 | 1 | U | No "0. Back" on the travel question | Deferred | The screen is close to the 160-character limit |
| F26 | 1 | S | Targets under 44 px | Partly fixed | #162: checkboxes are now 26 px, and Sign out is 44 px on narrow screens. Sign out is still 36 px on desk laptops |
| F27 | 1 | S | "Move up" starts at place 1 | Deferred | A one-line fix |
| F28 | 1 | S | "Call next patient" doesn't show who will be called | Deferred | A small fix |
| U1 | user test | SMS | No "come now" text for patients who chose "under 15 min" | Fixed | #178, deployed the same night ([decision](../../../decisions/2026-12-17-next-in-line-always-gets-the-come-now-text.md)) |
| U2 | user test | U, W | A shared phone number blocked a second join | Kept | The rule stops one person holding many places. In tests, use one number per participant |
| U3 | user test | U | Had to dial again to see the full time | Deferred | Same as F02 |
| U4 | user test | S | The staff board takes a little learning | No change | Both testers who tried it finished alone in 2 to 3 minutes |

## Counts

- Expert findings: 3 fixed (F04, F08, F19), 2 partly fixed (F03, F26), 23 deferred. Of the five major findings (F01 to F05), F04 is fixed and the not-found half of F03; F01, F02 and F05 are still open.
- User tests: 1 fixed (U1), 1 kept by design (U2), 1 deferred (U3), 1 left as is (U4).

## What to fix first after the talk

The copy fixes are cheap and stop the screens promising things the product doesn't do: F06, F10, F16, F20 and F21. Then the USSD cancel confirm (F01) and the board's ticket search (F05).
