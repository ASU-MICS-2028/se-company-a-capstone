# Twɛn user flows

**Owner:** Liza Aikins (#6). **Used by:** the wireframes (#6), the usability tests (#30), the diagrams (#7) and the frontend (#10).

A **user flow** shows the steps one person takes to finish one task, including the choices and what goes wrong. There is one flow for each core user story ([user stories](../requirements/user-stories.md)), followed by the [personas](personas.md). Each flow names its story and its scenario ([scenarios](../requirements/scenarios.md)).

**Built or not.** Every flow says which screens Kobina has built (#10: PRs #67, #68, #78, #83, #84 and #97, checked on 6 Dec) and which are still to come. The screens not yet built are the ones the wireframes must design from scratch.

**Reading the diagrams.** Rectangles are screens or steps. Diamonds are choices. Rounded boxes are where the flow ends. Every box says what happens in words, so nothing depends on colour.

| Flow | Who | Story | Scenario | Built? |
|---|---|---|---|---|
| [1. Join by USSD](#1-join-by-ussd) | Adwoa | US01, US02, US05, US13 | S1, S2, S7 | No: backend (#8) |
| [2. Join on the web and follow the ticket](#2-join-on-the-web-and-follow-the-ticket) | Kwame | US03 | S1, S2 | Yes: `/join`, `/ticket` |
| [3. From "come now" to the desk](#3-from-come-now-to-the-desk) | Any patient | US04, US15 | S2 | Texts: no (#8). Ticket page: yes |
| [4. Desk ticket for a walk-in](#4-desk-ticket-for-a-walk-in) | Records staff | US06 | S3 | Yes: "New walk-in" dialog |
| [5. Check in, call next, mark done](#5-check-in-call-next-mark-done) | Comfort | US07 | S3 | Yes: `/staff` |
| [6. A patient who isn't there](#6-a-patient-who-isnt-there) | Comfort | US08 | S4 | Yes: `/staff` |
| [7. Move a patient ahead](#7-move-a-patient-ahead) | Comfort | US09 | S5 | Yes: move-up dialog |
| [8. The internet goes down](#8-the-internet-goes-down) | Records staff | US10 | S6 | Yes: offline bar, refusals list, "This laptop" switch |
| [9. Staff log in](#9-staff-log-in) | Any staff | US16 | S3 | No |

---

## 1. Join by USSD

**Adwoa** joins from home with her button phone, and later checks or cancels. Story US01, US02, US05; the service status is US13 (Should). Every screen is 160 characters or fewer (CON08).

```mermaid
flowchart TD
    A([Adwoa dials the clinic's code]) --> B{Already has an<br/>active ticket?}
    B -- Yes --> K
    B -- No --> C["Menu: clinic name<br/>+ service status, e.g. 'Doctor in today' (Should)<br/>1 Join the queue · 2 Check my ticket"]
    C -- "1 Join" --> D["How long does it take you to get here,<br/>including waiting for transport?<br/>1 Under 15 min · 2 15-30 · 3 30-60 · 4 Over 1 h"]
    D --> E(["END: Ticket B-047. 26th in line.<br/>Expected 10:30-11:00. Leave home by 9:30.<br/>We will SMS you when to leave."])
    C -- "2 Check" --> F{Has an<br/>active ticket?}
    F -- No --> G(["END: You have no ticket today.<br/>Dial again and choose 1 to join."])
    F -- Yes --> K["Your ticket: code, place,<br/>expected range, leave home by<br/>1 Cancel my ticket"]
    K -- "1 Cancel" --> L(["END: Ticket cancelled."])
    K -- "No answer" --> M([Session ends; ticket kept])
    E --> N[[Flow 3: waits at home for the texts]]
```

**What can go wrong**
- The network repeats a step: only one ticket is made (NFR08).
- The session times out after 10 s: each step must answer in time (NFR01).
- The prescriber is away: the menu says so before "Join", so she can decide not to travel (FR26).

**Open point:** the contract's menu still starts with a language screen ("1 English, 2 Twi"). With English only, it is left out here (USE03); dropping it is the backend owner's call (#8).

---

## 2. Join on the web and follow the ticket

**Kwame** joins for his mother from his smartphone, then follows her ticket. Story US03. Built: `/join` and `/ticket/:id`.

```mermaid
flowchart TD
    A([Kwame opens the join page]) --> B["Join today's queue<br/>Your phone number<br/>How long does it take you to get here?<br/>(include waiting for a trotro or taxi)<br/>Consent tick box · purpose notice (SEC12)"]
    B --> C[Get my ticket]
    C --> D{Answers OK?}
    D -- "Missing or wrong" --> E["Each problem explained in words;<br/>focus moves to the first one"]
    E --> B
    D -- Yes --> F{Server answer}
    F -- "409: number already in the queue" --> G(["Told to check by USSD;<br/>nothing about the other ticket shown"])
    F -- "429: too many tries" --> H(["Wait a minute, then try again"])
    F -- "Lost answer" --> I[Page retries with the same key] --> J
    F -- "Ticket made" --> J["Ticket page: code, place, expected range,<br/>'Leave home around 9:30'"]
    J --> K{Ticket changes}
    K -- "Text sent" --> L["'It's time: Leave now'"]
    K -- "Checked in" --> M["'You're checked in. Please wait nearby.'"]
    K -- "Called" --> N["'It's your turn. Go to the desk now.'"]
    K -- "Seen / missed / cancelled" --> O(["A closing message:<br/>seen, missed (ask at the desk) or cancelled"])
```

**What can go wrong**
- No connection: the page shows the last ticket it had, with the time it was saved.
- The link is opened after midnight: "We can't find this ticket" (SEC05).

**Open point:** the built page has an EN / Twi switch in the corner. With English only, it should go. To raise with Kobina (#10).

---

## 3. From "come now" to the desk

**Any patient** waiting at home or work. Story US04 and US15 (update texts, Should).

```mermaid
flowchart TD
    A([Patient waits at home or work]) --> B{Expected start moved<br/>15 min or more?}
    B -- Yes --> C["Update text with the new range (FR31)"] --> A
    B -- No --> D{Wait has fallen to the top<br/>of the travel band + buffer?}
    D -- No --> A
    D -- Yes --> E["'Come now' text: place in line,<br/>expected time, clinic name"]
    E --> F{Text delivered?}
    F -- "Failed" --> G["Board shows 'Text failed';<br/>staff hold the place"]
    F -- Yes --> H[Patient travels, including<br/>waiting for a car]
    H --> I{Arrives before the<br/>hold window ends?}
    I -- Yes --> J[[Flow 5: staff check them in]]
    I -- No --> K["Board shows 'Late'; place kept"] --> L[[Flow 6: the nurse decides]]
```

**What can go wrong**
- The SMS provider is down: the text waits in the outbox and goes once it is back. The hold window counts from when it was *sent* (UST07).
- The front-desk board is offline: no new texts go out until it has caught up (FR24).

---

## 4. Desk ticket for a walk-in

**Records staff** give a ticket to a patient at the desk, with or without a phone. Story US06. Built: the "New walk-in" dialog (#84).

```mermaid
flowchart TD
    A([A walk-in patient at the desk]) --> B[New walk-in]
    B --> C["Dialog: phone (optional) · Language for texts<br/>☐ They'll wait away and come back when texted<br/>→ Time to get back here"]
    C --> D{Valid?}
    D -- "Phone looks wrong" --> E["'That phone number doesn't look right.<br/>Try 024 400 0111, or leave it empty.'"] --> C
    D -- "Wait away, no phone" --> F["'To wait away and come back when texted,<br/>the patient needs a phone.'"] --> C
    D -- "Wait away, no time chosen" --> G["'Choose how long it takes them to get back here.'"] --> C
    D -- Yes --> H[Issue ticket]
    H --> I["Code shown, e.g. B-047, to write<br/>on a chit. 'They join the end of the queue.'"]
    I --> J{Emergency?}
    J -- Yes --> K[[Flow 7: move them ahead]]
    J -- No --> L([Patient waits in line or goes home])
```

**Offline:** the dialog says "Offline: this ticket will be B-9xx. It joins the queue when the connection is back." When 901 to 999 are all used: "Give paper numbers until the connection is back."

**Open point:** the dialog has a "Language for texts" choice with English and Twi. With English only, it should go. To raise with Kobina (#10).

---

## 5. Check in, call next, mark done

**Comfort** runs the morning queue. Story US07. Built: `/staff`. Each action is 2 taps or fewer (USE01).

```mermaid
flowchart TD
    A([Comfort opens Today's queue]) --> B{Patient arrives?}
    B -- Yes --> C["Check in B-011 → 'Arrived'; place kept"] --> B
    B -- "Ready for the next" --> D[Call next patient]
    D --> E{Anyone checked in?}
    E -- No --> F(["'Nobody has checked in yet.'"])
    E -- Yes --> G["First patient who is here → 'At desk';<br/>'B-011 called to the desk.'"]
    G --> H{Patient comes to the desk?}
    H -- Yes --> I["Mark done → 'Done'"] --> B
    H -- No --> J[[Flow 6]]
```

**What can go wrong:** the answer to a tap is lost and the board retries: only one patient is called (NFR08). An action the server refuses shows the reason on the board.

---

## 6. A patient who isn't there

**Comfort** decides what happens to a patient who doesn't answer, or arrives late. Story US08. Built: `/staff`. The system never marks a no-show by itself (FR10).

```mermaid
flowchart TD
    A([Called patient doesn't come,<br/>or ticket shows 'Late']) --> B{What does Comfort do?}
    B -- "Stepped out" --> C["Recall → back behind everyone<br/>who is here now; logged"]
    C --> D[[Flow 5: called again later]]
    B -- "Wait longer" --> E([Nothing changes])
    B -- "Not coming" --> F[Mark missed]
    F --> G{"Confirm: mark B-011 missed?"}
    G -- Keep --> E
    G -- "Yes, missed" --> H(["'Missed'; ticket closed; logged"])
```

---

## 7. Move a patient ahead

**Comfort** moves an emergency or priority patient ahead, by the clinic's rules. Story US09. Built: the move-up dialog.

```mermaid
flowchart TD
    A([Emergency or priority patient]) --> B["Move up B-031 → dialog opens"]
    B --> C["Choose a reason: Pregnant · Older person ·<br/>Disability · Emergency · Correcting a mistake<br/>New place · Note"]
    C --> D{Valid?}
    D -- "No reason" --> E["'Choose a reason. Every move is logged.'"] --> C
    D -- "Correction, no note" --> F["'Say what the mistake was in the note.'"] --> C
    D -- Yes --> G(["Moved; everyone behind shifts down one;<br/>logged with who, why, from and to"])
    B -- Escape --> H([Dialog closes; focus back on Move up])
```

The reason is shown only to staff, never on the patient's page, USSD or texts (SEC03).

---

## 8. The internet goes down

**Records staff** keep the queue running through an outage. Story US10. Built: the offline bar, the "Couldn't apply after the outage" list and the "This laptop" switch (#78, #83, #84).

```mermaid
flowchart TD
    Z(["Once: tick 'This laptop' is the front desk's board"]) --> A
    A([Connection drops]) --> B["Bar: offline; changes are saved on this laptop;<br/>'3 changes waiting to send.'"]
    B --> C["Staff keep checking in, calling,<br/>marking done or missed"]
    B --> D["Walk-ins get codes B-901 to B-999"]
    C --> E{Connection back?}
    D --> E
    E -- No --> C
    E -- Yes --> F[Board sends every saved tap in order,<br/>with the time it was tapped]
    F --> G{Any tap refused?}
    G -- No --> H(["'Nothing waiting to send.' Texts resume"])
    G -- Yes --> I["'Couldn't apply after the outage':<br/>each refused tap, with the reason"] --> J([Staff check each one with<br/>the patient, then mark it sorted]) --> H
```

**What can go wrong:** the staff member is signed out during the outage. The bar says "Signed out. Sign in again to keep the board up to date." and the saved taps go when they sign in again.

---

## 9. Staff log in

**Any staff member** logs in with their role's account. Story US16. **Not built yet** (#91).

```mermaid
flowchart TD
    A([Staff opens the board]) --> B["Log in: account name, password"]
    B --> C{Correct?}
    C -- No --> D["'That didn't work. Check the name<br/>and password.' (doesn't say which)"] --> B
    C -- Yes --> E["Today's queue, with only<br/>this role's actions"]
    E --> F{Tries an action<br/>outside the role?}
    F -- Yes --> G(["Refused, with the reason"])
    F -- No --> H([Action done and logged with<br/>this account])
```

---

## What the flows show for the wireframes

| To wireframe | Why |
|---|---|
| **From Kobina's screens:** staff queue, move-up dialog, mark-missed confirm, walk-in dialog, offline bar and refusals list, "This laptop" switch, join page, ticket page (each state) | Built. The wireframes record them at low fidelity and note changes (the Twi choices, the purpose notice). |
| **New:** USSD menu (all screens in flow 1) | Adwoa's main channel; no screen to copy |
| **New:** staff login, "prescriber away" switch | A Must (US16) and a Should (US13) with no screen yet |
