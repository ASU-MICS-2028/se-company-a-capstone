# Heuristic review of the built screens (Nielsen's 10)

Part of the usability evaluation for [#30](https://github.com/ASU-MICS-2028/se-company-a-capstone/issues/30). Summary and limits in the [README](README.md).

**Who reviewed:** one reviewer, Claude Code (an AI), on 16 Dec 2026, asked by Joseph Etse. No teammate and no patient or nurse took part. Read every rating as one expert opinion, not a measured result.

**What was reviewed:** `main` at commit `004ba77` (after #143, the flat design).

- **Patient web page** (`/join`, `/ticket/...`) and **staff board** (`/staff`, `/staff/sign-in`): run on the in-memory mock API (`npm run dev`, no backend), at 390 px (phone) and 1440 px (desk laptop), Ghana time. Screenshots are in [screens/](screens/).
- **USSD menu**: drawn from `backend/app/ussd_api.py`, the code that builds each screen, for a sample ticket B-047 (26th in line, expected 10:30-11:00, travel band 30-60 min, at 09:00). Every screen is in the [appendix](#appendix-every-ussd-screen). No phone or USSD simulator was used.

## How each problem is rated

Nielsen's severity scale:

| Rating | Meaning |
|---|---|
| 0 | Not a usability problem |
| 1 | Cosmetic: fix if there is time |
| 2 | Minor: low priority |
| 3 | Major: important to fix before real use |
| 4 | Catastrophe: must fix before release |

The 10 heuristics, by number: H1 visibility of system status, H2 match between system and the real world, H3 user control and freedom, H4 consistency and standards, H5 error prevention, H6 recognition rather than recall, H7 flexibility and efficiency of use, H8 aesthetic and minimalist design, H9 help users recognise, diagnose and recover from errors, H10 help and documentation.

## Findings

28 problems: 0 at 4, 5 at 3, 14 at 2, 9 at 1. Channel: U = USSD, W = web page, S = staff board.

### Severity 3

| ID | Ch. | Problem | Heuristic | Evidence | Fix |
|---|---|---|---|---|---|
| F01 | U | **Cancel has no "are you sure?".** On "Check my ticket", pressing 1 cancels at once. On a button phone, 1 is also the key a patient presses most (it is "Join" on the first screen). A wrong press loses her place, and joining again puts her at the back. | H5, H3 | Appendix: "Check my ticket (waiting)", then "Cancelled" | Add one screen: "Cancel ticket B-047? 1. Yes, cancel 2. No, keep it". USE03 limits the join path to three screens, not the cancel path. |
| F02 | U | **The ticket is gone once the END screen closes.** The join screen is the only place the code (B-047) and "Leave home by 09:30" appear until the "come now" text. No text is sent on joining (`worker.py`: the "come now" text "is the only text a patient gets"). Adwoa must remember the code and the time, or dial again. | H6, H1 | Appendix: "New ticket"; `backend/app/worker.py` | Send one short text on joining with the code and the leave-home time. If the SMS cost rules that out, end the screen with "Dial again and choose 2 to see this." |
| F03 | W | **The web ticket link is easy to lose, and the help points to things that don't exist.** The link is only in the browser's address bar: no text carries it, and the page never says "keep this page". If Kwame closes the tab, the "not found" page tells him to "check the link in your text message" (there is none) or "dial the USSD code" (no code given). | H9, H10, H6 | `web-03-ticket-new.png`, `web-04-ticket-not-found.png` | On the ticket page: "Bookmark this page, or dial the clinic's code (for now the class's shared *920*260#) and choose 2." On the not-found page, drop the text-message line and show the code. |
| F04 | W | **The page promises texts that are never sent.** The join page says "We text your ticket and when to leave to this number"; the ticket page says "We'll text you if this changes". Only the "come now" text exists: no ticket text and no update text (US15, a Should, is not built). A patient who waits for an update text won't get one. | H1, H2 | `web-01-join.png`, `web-03-ticket-new.png`; `backend/app/worker.py` | Say only what is sent today: "We text you when it's time to leave." Put the update line back when US15 ships. |
| F05 | S | **No way to find a ticket by its code.** To check in B-047, Comfort scrolls the table. Each row is about 70 px tall; with 50 to 150 patients before noon (finding B1) the list runs to several screens, and the order changes as people are checked in and called. | H7 | `staff-03-board.png` (14 mock tickets already fill more than one screen) | A "Find ticket" box above the table that filters by code or the last two phone digits, with the cursor in it after each action. |

### Severity 2

| ID | Ch. | Problem | Heuristic | Evidence | Fix |
|---|---|---|---|---|---|
| F06 | U, W | **"Leave soon" next to "we'll text you when to leave".** When the turn is close but the text hasn't gone, USSD says "Leave home soon. We will SMS you when to leave." and the web page says "Leave soon ... We'll text you the moment it's time to leave." The patient can't tell whether to go now or wait. (The hold window does protect her, but she isn't told.) | H2, H4 | Appendix: "New ticket (waiting, turn close)"; `web-03-ticket-new.png` | One plain instruction: "Get ready. We text you when to go, and hold your place after the text." |
| F07 | W | **The web join page doesn't say whether the doctor is in.** The USSD menu shows "Doctor away today" before joining (FR26, US13); the web page shows nothing, so Kwame can join and travel on a day the prescriber is away. | H1, H4 | `web-01-join.png` vs appendix "Menu, doctor away" | Show the same service line above the form. Needs the clinic status in a public endpoint (a contract change). |
| F08 | W | **No cancel on the web ticket page, and no hint how.** Cancelling is USSD only (contract `cancelTicket` is staff-only), but the page doesn't say so. | H3, H10 | `web-04-ticket-waiting.png` | Add "Can't come? Dial the clinic's code, choose 2, then 1," with the code written out. |
| F09 | U | **The travel question is long for someone who reads short English.** "How long does it take you to get here, including waiting for transport?" is 72 characters before the options. Adwoa reads short menus she uses often, such as MoMo, but long English is hard for her (personas). | H2, H8 | Appendix: "Travel band question" | "Time to get here, with trotro wait?" (34 characters), and test it with real users. |
| F10 | U | **"You may not be seen today" with no next step,** followed by "We will SMS you when to leave", which reads as a contradiction. | H9 | Appendix: "Not seen today" | "You may not be seen today. Reply 1 to cancel, or keep it and we text you if your turn comes." |
| F11 | U, W | **English only.** Adwoa speaks Twi. This is a team decision (3 Dec, 6 Dec), not an oversight; it stays a usability cost for her. | H2 | `decisions/2026-12-03-english-only-twi-is-a-future-feature.md` | Deferred by decision. Test the English screens with Twi speakers before the pilot. |
| F12 | S | **An old message stays and contradicts the bar after reconnecting.** "B-012 checked in. Saved on this laptop. It will be sent when the connection is back." stays under "Back online. 2 changes sent." | H1 | `staff-12-back-online.png`, `staff-14-conflict-listed.png` | Clear or update the result message when the outbox empties. |
| F13 | S | **The board jumps when a result message appears.** The message line is empty until the first action, then about 60 px tall, so "Call next patient" and every row move down under the pointer. | H5 | `staff-03-board.png` (call card at y 105) vs `staff-05-after-check-in-and-call.png` (y 167) | Reserve the line's height from the start, or show results where they don't move the table. |
| F14 | S | **The conflicts list only lets staff dismiss.** Each refused action has one button, "Sorted". There is no "show this ticket" or "do it again", and the heading says "The queue changed while this laptop was offline" even when the reason was that the day closed. | H9, H7 | `staff-14-conflict-listed.png` | Add "Show ticket" (scroll to and highlight the row) and, where it still makes sense, "Try again". Word the heading to fit any reason. |
| F15 | S | **No undo for check in or mark done.** A tap on the wrong row's "Check in" can't be reversed from the board (only "Recall" exists, and only for a called patient). | H3 | `staff-03-board.png` | Offer "Undo" in the result message for a few seconds, removing the action from the outbox before it is sent, and a "correcting a mistake" path for one already sent. |
| F16 | S | **The walk-in form offers Twi texts.** "Language for texts: English / Twi", but every text is English only (decision of 3 Dec). | H2, H4 | `staff-08-walk-in-online.png`, `staff-10-offline-walk-in-dialog.png` | Remove the choice until Twi texts exist. |
| F17 | S | **The offline walk-in number is easy to miss.** B-901 appears in a grey sentence in the form and then in the result line, which the next tap replaces. Comfort has to copy it onto a paper chit (UST02). | H6, H1 | `staff-10-offline-walk-in-dialog.png`, `staff-11-offline-board.png` | After issuing, show the number large in the dialog with a "Done" button, so it stays until it is written down. |
| F18 | S | **"Prescriber away today" looks the same as "Prescriber in today".** Only the words change. The board says "Prescriber"; patients read "Doctor". | H1, H4 | `staff-03-board.png` vs `staff-05-after-check-in-and-call.png` | Use the urgent style for "away". Use one word on both sides, or explain it in the dialog ("patients read: Doctor away today", which the preview already does). |
| F19 | S | **"Logged today" names the role account, not the person.** Accounts are named after roles (decision of 16 Dec), so when two nurses share "nurse", the log can't say who moved a patient up. US09 asks for the action to be "logged with my name". (The mock shows "Ama B." from a demo name list.) | H1 | `staff-05-after-check-in-and-call.png`; `decisions/2026-12-16-staff-roles-and-login.md` | Ask for initials at sign-in and add them to each event, or one account per person later. |

### Severity 1

| ID | Ch. | Problem | Heuristic | Evidence | Fix |
|---|---|---|---|---|---|
| F20 | U | "Expected 10:30-11:00" doesn't say expected for what. The web page says "Expected at the desk". | H4 | Appendix | "At desk 10:30-11:00." |
| F21 | W | The phone format example ("like 024 400 0111") appears only after an error. | H6 | `web-01-join.png`, `web-02-join-errors.png` | Put the example in the hint under the field. |
| F22 | W | After check-in the page still says "Show this ticket number at the front desk when you arrive." | H2 | `web-07-ticket-checked-in.png` | Hide that line once the ticket is checked in. |
| F23 | S | The "only the front desk's laptop can issue walk-in numbers" message stays after ticking "This is the front desk". | H1 | `staff-10-offline-walk-in-dialog.png` | Clear it when the switch changes. |
| F24 | S | "The board is open in another tab" gives no way to take over here if that tab is lost in another window. | H3 | `staff-13-other-tab.png` | Add "Use this tab instead" (the other tab then shows this notice). |
| F25 | U | No "0. Back" on the travel question; a patient who chose the wrong menu item has to hang up and dial again. | H3 | Appendix | Add "0. Back" if it fits in 160 characters (the wrong-key version is at 153). |
| F26 | S | Some targets are under the 44 px house rule from #143: "Sign out" (36 px tall), the checkboxes (22 px on the board, 26 px on the join page). Their labels are clickable, so the real target is larger. | H5 | [accessibility.md](accessibility.md) | Make "Sign out" 44 px tall and the boxes 24 px or more. |
| F27 | S | "Move up" starts with "New place: 1", so the quickest path moves a patient to the very front. | H5 | `staff-06-move-up.png` | Leave the field empty, or start at the current place minus one. |
| F28 | S | "Call next patient" doesn't show who will be called until after the tap. | H1 | `staff-03-board.png` | Show "Next: B-006" on or beside the button. |

## What works well

These are worth keeping as the screens change:

- Every status is in words ("Booked", "Arrived", "At desk", "Text failed", "Texted to come"), never colour alone (ACC03).
- Errors say what to do and move focus to the first problem (join page, sign-in, dialogs) (ACC06, H9).
- "Mark missed" asks first, and "Keep" changes nothing (USE06).
- The offline bar says since when, how many changes wait, and that new USSD and web patients appear later. "Not sent yet" tags in "Logged today" match it.
- A wrong USSD key repeats the same screen with "Please reply 1 or 2." rather than ending the session. Every screen fits in 160 GSM characters, and a test checks the longest cases.
- The USSD menu shows "Doctor away today" and the staff note before "Join" (FR26). The service dialog previews exactly what patients will read.
- Joining by USSD takes three screens: menu, travel band, ticket (USE03).

## Appendix: every USSD screen

Rendered by `ussd_render.py` (in [scripts/](scripts/)) from the functions in `backend/app/ussd_api.py`, at 09:00 for ticket B-047. Clinic name: the mock's "Demo District Hospital OPD". `CON` means the screen waits for a reply; `END` ends the session.

#### Menu, service not set

Keys typed: none (the patient dials the code). 73 of 160 characters.

```text
CON Twen: Demo District Hospital OPD
1. Join the queue
2. Check my ticket
```

#### Menu, doctor in

90 of 160 characters.

```text
CON Twen: Demo District Hospital OPD
Doctor in today.
1. Join the queue
2. Check my ticket
```

#### Menu, doctor away, with the staff note

127 of 160 characters.

```text
CON Twen: Demo District Hospital OPD
Doctor away today. Nurses are in. Doctor back Monday.
1. Join the queue
2. Check my ticket
```

#### Menu after a wrong key

Keys: `9`. 111 of 160 characters.

```text
CON Please reply 1 or 2.
Twen: Demo District Hospital OPD
Doctor in today.
1. Join the queue
2. Check my ticket
```

#### Travel band question

Keys: `1`. 132 of 160 characters.

```text
CON How long does it take you to get here, including waiting for transport?
1. Under 15 min
2. 15-30 min
3. 30-60 min
4. Over 1 hour
```

#### Travel band after a wrong key

Keys: `1*9`. 153 of 160 characters.

```text
CON Please reply 1 to 4.
How long does it take you to get here, including waiting for transport?
1. Under 15 min
2. 15-30 min
3. 30-60 min
4. Over 1 hour
```

#### New ticket, leave-home time known

Keys: `1*3`. 105 of 160 characters.

```text
END Ticket B-047. 26th in line. Expected 10:30-11:00. Leave home by 09:30. We will SMS you when to leave.
```

#### New ticket, turn close

Keys: `1*3`, expected 09:20-09:40. 101 of 160 characters.

```text
END Ticket B-047. 26th in line. Expected 09:20-09:40. Leave home soon. We will SMS you when to leave.
```

#### Join again while holding a ticket

Keys: `1`. 122 of 160 characters.

```text
END You already have ticket B-047. 26th in line. Expected 10:30-11:00. Leave home by 09:30. We will SMS you when to leave.
```

#### Check my ticket (waiting)

Keys: `2`. 125 of 160 characters.

```text
CON Ticket B-047. 26th in line. Expected 10:30-11:00. Leave home by 09:30. We will SMS you when to leave.
1. Cancel my ticket
```

#### Check my ticket (texted to come)

Keys: `2`. 121 of 160 characters.

```text
CON Ticket B-047. 26th in line. Expected 10:30-11:00. Leave home now. We hold your place until 10:45.
1. Cancel my ticket
```

#### Check my ticket (checked in)

Keys: `2`. 93 of 160 characters.

```text
END Ticket B-047. 26th in line. Expected 10:30-11:00. You are checked in. Please wait nearby.
```

#### Check my ticket (called)

Keys: `2`. 54 of 160 characters.

```text
END Ticket B-047. It is your turn. Go to the desk now.
```

#### Check my ticket after a wrong key

Keys: `2*7`. 151 of 160 characters.

```text
CON Please reply 1 to cancel.
Ticket B-047. 26th in line. Expected 10:30-11:00. Leave home by 09:30. We will SMS you when to leave.
1. Cancel my ticket
```

#### Cancelled

Keys: `2*1`. 75 of 160 characters.

```text
END Ticket B-047 is cancelled. Dial again and choose 1 if you need to join.
```

#### No ticket today

Keys: `2`. 75 of 160 characters.

```text
END You have no ticket in the queue today. Dial again and choose 1 to join.
```

#### Expected range runs past midnight

Keys: `2`. 125 of 160 characters.

```text
CON Ticket B-047. 26th in line. Expected after 23:30. Leave home by 22:30. We will SMS you when to leave.
1. Cancel my ticket
```

#### Not seen today

Keys: `2`. 109 of 160 characters.

```text
CON Ticket B-047. 26th in line. You may not be seen today. We will SMS you when to leave.
1. Cancel my ticket
```

#### Something failed

Any step. 75 of 160 characters.

```text
END Sorry, Twen has a problem right now. Please try again in a few minutes.
```

#### Class simulator on the shared code, join or cancel

Keys: `1*3`, simulated session. 90 of 160 characters.

```text
END This is the simulator, so nothing was saved. Dial from a real phone to join or cancel.
```
