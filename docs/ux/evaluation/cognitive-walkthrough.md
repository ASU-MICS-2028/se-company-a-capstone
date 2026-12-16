# Cognitive walkthrough of the core tasks

Part of the usability evaluation for [#30](https://github.com/ASU-MICS-2028/se-company-a-capstone/issues/30). Summary and limits in the [README](README.md).

**Who walked through:** Claude Code (an AI), 16 Dec 2026, playing each [persona](../personas.md) from what the personas file says about them. No real patient or nurse was involved, so every answer below is a prediction to be checked in the [user tests](user-test-protocol.md).

## Method

A cognitive walkthrough (Wharton, Rieman, Lewis and Polson, 1994) steps through a task the way a first-time user would, and asks four questions at each step:

1. **Goal:** will the user try to achieve the right effect?
2. **Notice:** will the user notice that the correct action is available?
3. **Connect:** will the user connect that action with the effect they want?
4. **Progress:** after the action, will the user see that things are going the right way?

Each answer is **Yes**, **Partly** or **No**. A Partly or No is a predicted failure point and links to a finding in the [heuristic review](heuristic-review.md) (F01 to F28). Screens: USSD from the [appendix](heuristic-review.md#appendix-every-ussd-screen), web and board from [screens/](screens/).

## Task 1. Adwoa joins by USSD on a button phone, then cancels

Adwoa, 34, tomato trader in Nsawam. Button phone, no data. Uses MoMo `*170#` on her own. Speaks Twi, reads short English menus. She picks 30-60 min because of the roadside wait for a trotro.

| Step | Action | Goal | Notice | Connect | Progress | Notes |
|---|---|---|---|---|---|---|
| 1 | Dial the clinic's code | Yes | Partly | Yes | Yes | She has to know the code. Nothing in the product tells her it (posters, the desk, a text are outside the app). The menu then names the clinic and, if set, "Doctor in today" or "Doctor away today", which answers her F1 worry before she travels. |
| 2 | Press 1 "Join the queue" | Yes | Yes | Yes | Yes | Two short options, like MoMo. A wrong key repeats the menu with "Please reply 1 or 2." |
| 3 | Press 3 "30-60 min" | Partly | Yes | Partly | Yes | The question is 72 characters of English before the options (F09). "Including waiting for transport" is the key idea, and it is at the end of the long sentence. Predicted risk: she picks her ride time, not ride plus wait. |
| 4 | Read the ticket screen | Yes | Yes | Partly | Partly | "Ticket B-047. 26th in line. Expected 10:30-11:00. Leave home by 09:30." Numbers come first (USE04). "Expected" doesn't say for what (F20). Once she presses OK the screen is gone and no text repeats it (F02): she has to remember B-047 and 09:30. |
| 5 | Later: dial again | Yes | Yes | Yes | Yes | Same menu. |
| 6 | Press 2 "Check my ticket" | Yes | Yes | Yes | Yes | Shows her ticket with "1. Cancel my ticket". |
| 7 | Press 1 "Cancel my ticket" | Yes | Yes | Yes | Partly | Works in one key, but with no "are you sure?" (F01). If she meant to check only and pressed 1 out of habit (1 was "Join" a moment ago), her place is gone. |
| 8 | Read "Ticket B-047 is cancelled." | Yes | Yes | Yes | Yes | Clear, and says how to join again. |

**Predicted failure points:** step 3 (long question), step 4 (nothing to keep), step 7 (no confirmation). **English only** (F11) runs under every step: the walkthrough assumes she reads these menus as well as she reads MoMo's, which our research could not check (no survey respondent had a button phone).

## Task 2. Kwame joins on the web and reads when to leave

Kwame, 29, bank teller in Accra, joining for his mother Maame Akosua (67, low vision). Smartphone with data, reads English.

| Step | Action | Goal | Notice | Connect | Progress | Notes |
|---|---|---|---|---|---|---|
| 1 | Open the join page | Yes | Partly | Yes | Yes | Like the USSD code, the address has to reach him from outside the app. The page opens with "Join today's queue" and one line on what happens next. It doesn't say whether the doctor is in (F07). |
| 2 | Type his phone number | Yes | Yes | Yes | Partly | The field has a clear label. The format example appears only after a mistake (F21). The hint says "We text your ticket ... to this number", which is not true today (F04). |
| 3 | Choose "30 to 60 min" | Yes | Yes | Yes | Yes | Large radio cards (44 px and more) with "Include waiting for a trotro or taxi." right under the question, which is clearer than the USSD wording. |
| 4 | Tick the consent box | Yes | Partly | Yes | Yes | The box is 26 px, under the 44 px house rule, though the whole sentence is clickable (F26). If he misses it, the error says exactly what to do and focus moves there (`web-02-join-errors.png`). |
| 5 | Press "Get my ticket" | Yes | Yes | Yes | Yes | The button reads "Getting your ticket…" while it works, then the ticket page opens. |
| 6 | Read when to leave | Yes | Yes | Partly | Yes | Code, place and "Expected at the desk" are large and first. When the turn is near, "Leave soon" sits next to "We'll text you the moment it's time to leave" (F06), so he can't tell whether to leave work now. When the text has gone, "Leave now" and "We hold your place until (time)" are clear (`web-04-ticket-notified-leave-now.png`). |
| 7 | Come back to the page later | Yes | No | Partly | Partly | Nothing tells him to keep or bookmark the link, and no text carries it (F03). If he closes the tab, the not-found page points to a text that doesn't exist. He can recover by USSD ("Check my ticket" works for his number), but the page doesn't give the code. |
| 8 | (If plans change) cancel | Yes | No | No | No | There is no cancel on the web page and no hint that USSD can do it (F08). |

**Predicted failure points:** step 6 ("leave soon" or wait?), step 7 (finding the ticket again), step 8 (cancel). For Maame Akosua looking at his phone: the page keeps working at 320 px and at 200% zoom with no sideways scrolling, and the time is in large type (see [accessibility.md](accessibility.md)).

## Task 3. Nurse Comfort runs the morning queue

Comfort, 46, OPD nurse-in-charge. Shared desktop at the OPD desk, about one outage a week, 50 to 150 patients before noon.

| Step | Action | Goal | Notice | Connect | Progress | Notes |
|---|---|---|---|---|---|---|
| 1 | Sign in as `nurse` | Yes | Yes | Yes | Yes | "Use your role's account: nurse, records or administrator." A wrong password says so in words (`staff-02-sign-in-wrong-password.png`). |
| 2 | Check in the patient at the desk (B-011) | Yes | Partly | Yes | Yes | "Check in" sits on each Booked row, named for screen readers ("Check in B-011"). Finding the row is the slow part: no search, and at 50 to 150 patients the table runs over several screens (F05). After the tap, the status changes to "Arrived" and a message says "B-011 checked in." But that message pushes the board down (F13). No undo if it was the wrong row (F15). |
| 3 | Call the next patient | Yes | Yes | Yes | Partly | "Call next patient" is the gold button, first in the tab order, with the count "3 checked in and waiting". It doesn't say who is next before the tap (F28). After it, "B-006 called to the desk." and the row turns gold with "At desk". |
| 4 | The internet goes; a walk-in arrives | Yes | Yes | Partly | Yes | The dark bar says "Offline since (time). You can keep working". On a laptop that isn't the front desk, "New walk-in" answers with a clear message to send the patient there (`staff-09-...`). On the front desk's laptop the form says "this ticket will be B-901". The form also offers Twi texts, which don't exist (F16). |
| 5 | Give the walk-in their number | Yes | Partly | Yes | Partly | B-901 is in small grey text in the form, then in a result line that the next tap replaces (F17). The row appears in the table as "Arrived", and "Logged today" marks it "Not sent yet". |
| 6 | The connection comes back | Yes | Yes | Yes | Partly | "Back online. 2 changes sent." appears, and the "Not sent yet" tags go. But the old "Saved on this laptop. It will be sent when the connection is back." message stays underneath, which contradicts it (F12). |
| 7 | Resolve a listed conflict | Yes | Yes | Partly | Partly | "Couldn't apply after the outage" lists each refused action with its time and reason, for example "23:40 B-013 checked in. From yesterday. Not sent, because that day's queue closed at midnight." The only button is "Sorted" (F14): she has to find B-013 herself (F05 again) and redo the check-in by hand. "Sorted" only hides the line, and nothing says that. |
| 8 | Set the prescriber away | Yes | Partly | Partly | Partly | "Change" next to "Prescriber in today" opens "Today's service". To say "away" she unticks "Prescriber in today" (a tick that means the opposite of what she came to do). The preview then shows exactly what patients will read ("Doctor away today. ..."), which helps. After saving, the header pill says "Prescriber away today" in the same style as "in" (F18). |

**Predicted failure points:** step 2 (finding the row), step 5 (copying the walk-in number), step 7 (no way to act on a conflict from the list), step 8 (untick to set away; the away state doesn't stand out).

## Summary

| Task | Steps | All Yes | With a Partly or No | Worst step |
|---|---|---|---|---|
| Adwoa: join and cancel by USSD | 8 | 4 | 4 | Cancel with no confirmation (F01) |
| Kwame: join on the web, know when to leave | 8 | 2 | 6 | Finding the ticket again (F03) |
| Comfort: run the queue through an outage | 8 | 1 | 7 | Acting on a listed conflict (F14, F05) |

The board does well on the first and fourth questions (staff know what to do, and the board shows it was done). Its weak spots are about finding the right row and following up after an outage. The patient channels are short and plain, and their weak spot is what is left once the screen closes: the USSD ticket and the web link.
