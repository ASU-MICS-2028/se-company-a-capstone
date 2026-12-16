# Twɛn high-fidelity designs

**Owner:** Liza Aikins (#6). **In Figma:** the team file, page "04 Develop · hi-fi prototype" ([link](https://www.figma.com/design/0GP0jfVBxCkrpufeOqn3AT/Nyansapo--Tw%C9%9Bn?node-id=2-5)). The images below were exported from that page on 17 Dec; Figma is the version to edit. They are Direction A, "Frosted clinic", which Liza finished on 10 Dec.

Each hi-fi screen keeps the content of its [low-fi wireframe](low-fi-wireframes.md) and gives it the new look. The short descriptions come from Liza's notes above each frame in Figma. Images are 1x, flattened on white and reduced to 256 colours or fewer to keep the repo small, so use Figma for exact colours.

## Patient: web pages (Kwame)

| Screen | What it shows | Link |
|---|---|---|
| ![Join · filled in](hifi/patient-join-filled-in.png) | **Join · filled in.** Ready to send: phone, travel time, the 30-day purpose notice and consent. Still has the EN / Twi switch as built (Twi texts are on hold). | [Figma](https://www.figma.com/design/0GP0jfVBxCkrpufeOqn3AT/Nyansapo--Tw%C9%9Bn?node-id=64-2) |
| ![Join · errors](hifi/patient-join-errors.png) | **Join · errors.** Sent empty. Each problem is in words under its field, and focus moves to the first one. | [Figma](https://www.figma.com/design/0GP0jfVBxCkrpufeOqn3AT/Nyansapo--Tw%C9%9Bn?node-id=64-185) |
| ![Join · can't reach Twɛn](hifi/patient-join-cant-reach-twen.png) | **Join · can't reach Twɛn.** The network failed. Sending again with the same details gives the same ticket, not a second one. | [Figma](https://www.figma.com/design/0GP0jfVBxCkrpufeOqn3AT/Nyansapo--Tw%C9%9Bn?node-id=64-377) |
| ![Ticket · leave home around](hifi/patient-ticket-leave-home-around.png) | **Ticket · leave home around.** Waiting, and the time is known: when to leave home, from the travel time. | [Figma](https://www.figma.com/design/0GP0jfVBxCkrpufeOqn3AT/Nyansapo--Tw%C9%9Bn?node-id=64-573) |
| ![Ticket · leave soon](hifi/patient-ticket-leave-soon.png) | **Ticket · leave soon.** The leave time has passed but the "come now" text has not gone yet, so the page never says more than the phone. | [Figma](https://www.figma.com/design/0GP0jfVBxCkrpufeOqn3AT/Nyansapo--Tw%C9%9Bn?node-id=64-753) |
| ![Ticket · in the queue](hifi/patient-ticket-in-the-queue.png) | **Ticket · in the queue.** No prediction yet, so the expected time reads "Not known yet". | [Figma](https://www.figma.com/design/0GP0jfVBxCkrpufeOqn3AT/Nyansapo--Tw%C9%9Bn?node-id=64-933) |
| ![Ticket · leave now](hifi/patient-ticket-leave-now.png) | **Ticket · leave now.** Texted to come. Matches the "come now" SMS, and the place is held. | [Figma](https://www.figma.com/design/0GP0jfVBxCkrpufeOqn3AT/Nyansapo--Tw%C9%9Bn?node-id=64-1113) |
| ![Ticket · checked in](hifi/patient-ticket-checked-in.png) | **Ticket · checked in.** Staff checked the patient in. | [Figma](https://www.figma.com/design/0GP0jfVBxCkrpufeOqn3AT/Nyansapo--Tw%C9%9Bn?node-id=64-1293) |
| ![Ticket · your turn](hifi/patient-ticket-your-turn.png) | **Ticket · your turn.** Called to the desk: gold words on deep maroon (5.9:1). | [Figma](https://www.figma.com/design/0GP0jfVBxCkrpufeOqn3AT/Nyansapo--Tw%C9%9Bn?node-id=64-1473) |
| ![Ticket · seen](hifi/patient-ticket-seen.png) | **Ticket · seen.** The visit is over, so the page stops updating. | [Figma](https://www.figma.com/design/0GP0jfVBxCkrpufeOqn3AT/Nyansapo--Tw%C9%9Bn?node-id=64-1640) |
| ![Ticket · missed](hifi/patient-ticket-missed.png) | **Ticket · missed.** No show: a maroon border and words, not colour alone. | [Figma](https://www.figma.com/design/0GP0jfVBxCkrpufeOqn3AT/Nyansapo--Tw%C9%9Bn?node-id=64-1807) |
| ![Ticket · cancelled](hifi/patient-ticket-cancelled.png) | **Ticket · cancelled.** Cancelled by the patient (USSD) or by staff. | [Figma](https://www.figma.com/design/0GP0jfVBxCkrpufeOqn3AT/Nyansapo--Tw%C9%9Bn?node-id=64-1960) |
| ![Ticket · no connection](hifi/patient-ticket-no-connection.png) | **Ticket · no connection.** The phone lost its connection: the last copy stays on screen and says how old it is. | [Figma](https://www.figma.com/design/0GP0jfVBxCkrpufeOqn3AT/Nyansapo--Tw%C9%9Bn?node-id=64-2113) |
| ![Ticket · can't find it](hifi/patient-ticket-cant-find-it.png) | **Ticket · can't find it.** A wrong or old link (404). | [Figma](https://www.figma.com/design/0GP0jfVBxCkrpufeOqn3AT/Nyansapo--Tw%C9%9Bn?node-id=64-2293) |
| ![Ticket · couldn't load](hifi/patient-ticket-couldnt-load.png) | **Ticket · couldn't load.** The network failed. One way out: Try again. | [Figma](https://www.figma.com/design/0GP0jfVBxCkrpufeOqn3AT/Nyansapo--Tw%C9%9Bn?node-id=64-2435) |

## Patient: USSD and SMS (Adwoa's button phone)

Real phones draw these screens themselves, so the design is the words: plain English, numbers first, 160 characters at most.

| Screen | What it shows | Link |
|---|---|---|
| ![1. Menu, doctor in](hifi/ussd-1-menu-doctor-in.png) | **1. Menu, doctor in.** CON, 90 of 160 characters. | [Figma](https://www.figma.com/design/0GP0jfVBxCkrpufeOqn3AT/Nyansapo--Tw%C9%9Bn?node-id=75-6187) |
| ![1b. Menu, doctor away](hifi/ussd-1b-menu-doctor-away.png) | **1b. Menu, doctor away.** CON, 107 of 160. Staff set this in Today's service. | [Figma](https://www.figma.com/design/0GP0jfVBxCkrpufeOqn3AT/Nyansapo--Tw%C9%9Bn?node-id=75-6188) |
| ![2. Travel time](hifi/ussd-2-travel-time.png) | **2. Travel time.** CON, 132 of 160. | [Figma](https://www.figma.com/design/0GP0jfVBxCkrpufeOqn3AT/Nyansapo--Tw%C9%9Bn?node-id=75-6189) |
| ![3. Your ticket](hifi/ussd-3-your-ticket.png) | **3. Your ticket.** END, 105 of 160. | [Figma](https://www.figma.com/design/0GP0jfVBxCkrpufeOqn3AT/Nyansapo--Tw%C9%9Bn?node-id=75-6190) |
| ![3b. Already have a ticket](hifi/ussd-3b-already-have-a-ticket.png) | **3b. Already have a ticket.** END, 122 of 160. One ticket per phone per day. | [Figma](https://www.figma.com/design/0GP0jfVBxCkrpufeOqn3AT/Nyansapo--Tw%C9%9Bn?node-id=75-6191) |
| ![4. Check my ticket](hifi/ussd-4-check-my-ticket.png) | **4. Check my ticket.** CON, 125 of 160. | [Figma](https://www.figma.com/design/0GP0jfVBxCkrpufeOqn3AT/Nyansapo--Tw%C9%9Bn?node-id=75-6192) |
| ![4b. Check, time to leave](hifi/ussd-4b-check-time-to-leave.png) | **4b. Check, time to leave.** CON, 120 of 160. | [Figma](https://www.figma.com/design/0GP0jfVBxCkrpufeOqn3AT/Nyansapo--Tw%C9%9Bn?node-id=75-6193) |
| ![4c. Check, your turn](hifi/ussd-4c-check-your-turn.png) | **4c. Check, your turn.** END, 54 of 160. | [Figma](https://www.figma.com/design/0GP0jfVBxCkrpufeOqn3AT/Nyansapo--Tw%C9%9Bn?node-id=75-6194) |
| ![5. Cancelled](hifi/ussd-5-cancelled.png) | **5. Cancelled.** END, 75 of 160. | [Figma](https://www.figma.com/design/0GP0jfVBxCkrpufeOqn3AT/Nyansapo--Tw%C9%9Bn?node-id=75-6195) |
| ![6. No ticket today](hifi/ussd-6-no-ticket-today.png) | **6. No ticket today.** END, 75 of 160. | [Figma](https://www.figma.com/design/0GP0jfVBxCkrpufeOqn3AT/Nyansapo--Tw%C9%9Bn?node-id=75-6196) |
| ![7. Something went wrong](hifi/ussd-7-something-went-wrong.png) | **7. Something went wrong.** END, 75 of 160. Any server error. | [Figma](https://www.figma.com/design/0GP0jfVBxCkrpufeOqn3AT/Nyansapo--Tw%C9%9Bn?node-id=75-6197) |
| ![8. "Come now" SMS](hifi/sms-8-come-now.png) | **8. "Come now" SMS.** 113 of 160. Still to add: the purpose sentence in the first text (#8 picks the words). | [Figma](https://www.figma.com/design/0GP0jfVBxCkrpufeOqn3AT/Nyansapo--Tw%C9%9Bn?node-id=75-6198) |

## Staff board (1440 × 900 desktop)

| Screen | What it shows | Link |
|---|---|---|
| ![Board · online](hifi/staff-board-online.png) | **Board · online.** Today's queue. Call next patient is the main action and the first the keyboard reaches. Statuses are words; warnings have an icon and a word. | [Figma](https://www.figma.com/design/0GP0jfVBxCkrpufeOqn3AT/Nyansapo--Tw%C9%9Bn?node-id=69-2433) |
| ![Board · new walk-in](hifi/staff-board-new-walk-in.png) | **Board · new walk-in.** Phone optional; ticking "wait away" asks for travel time. Still has "Language for texts" as built. | [Figma](https://www.figma.com/design/0GP0jfVBxCkrpufeOqn3AT/Nyansapo--Tw%C9%9Bn?node-id=70-2866) |
| ![Board · move up](hifi/staff-board-move-up.png) | **Board · move up.** A reason from the fixed list is required, and every move is logged with the staff name. | [Figma](https://www.figma.com/design/0GP0jfVBxCkrpufeOqn3AT/Nyansapo--Tw%C9%9Bn?node-id=70-3156) |
| ![Board · confirm missed](hifi/staff-board-confirm-missed.png) | **Board · confirm missed.** The row asks again: "Yes, mark B-014 missed" or Keep. | [Figma](https://www.figma.com/design/0GP0jfVBxCkrpufeOqn3AT/Nyansapo--Tw%C9%9Bn?node-id=70-3441) |
| ![Board · Today's service](hifi/staff-board-todays-service.png) | **Board · Today's service.** One switch and a short note; patients see it in the USSD menu and texts before they travel. | [Figma](https://www.figma.com/design/0GP0jfVBxCkrpufeOqn3AT/Nyansapo--Tw%C9%9Bn?node-id=70-3831) |
| ![Board · offline](hifi/staff-board-offline.png) | **Board · offline.** The board keeps working from a copy on this laptop. Each change shows "Not sent yet" until it goes out. | [Figma](https://www.figma.com/design/0GP0jfVBxCkrpufeOqn3AT/Nyansapo--Tw%C9%9Bn?node-id=71-4616) |
| ![Board · offline walk-in](hifi/staff-board-offline-walk-in.png) | **Board · offline walk-in.** On the front desk laptop a walk-in gets a number from the offline range (B-901 to B-999) at once. | [Figma](https://www.figma.com/design/0GP0jfVBxCkrpufeOqn3AT/Nyansapo--Tw%C9%9Bn?node-id=71-5146) |
| ![Board · back online, one problem](hifi/staff-board-back-online-one-problem.png) | **Board · back online, one problem.** Changes went out, but one couldn't be applied because the queue changed meanwhile. Staff check it with the patient, then press Sorted. | [Figma](https://www.figma.com/design/0GP0jfVBxCkrpufeOqn3AT/Nyansapo--Tw%C9%9Bn?node-id=71-5714) |
| ![Board · open in another tab](hifi/staff-board-open-in-another-tab.png) | **Board · open in another tab.** The board is open twice on one laptop: only one tab sends changes, so they go out in order. | [Figma](https://www.figma.com/design/0GP0jfVBxCkrpufeOqn3AT/Nyansapo--Tw%C9%9Bn?node-id=71-5959) |
| ![Sign in](hifi/staff-sign-in.png) | **Sign in.** One account per role (nurse, records, administrator); the branch comes with the account. | [Figma](https://www.figma.com/design/0GP0jfVBxCkrpufeOqn3AT/Nyansapo--Tw%C9%9Bn?node-id=71-6268) |
| ![Sign in · wrong password](hifi/staff-sign-in-wrong-password.png) | **Sign in · wrong password.** One message for a wrong account or password, so it doesn't say which accounts exist. | [Figma](https://www.figma.com/design/0GP0jfVBxCkrpufeOqn3AT/Nyansapo--Tw%C9%9Bn?node-id=71-6431) |

## Accessibility: screen-reader notes (16 Dec)

| Screen | What it shows | Link |
|---|---|---|
| ![Screen-reader notes](hifi/screen-reader-notes.png) | **Screen-reader notes.** Blue numbered badges on key screens show the order a screen reader reads them in and what it says. See [accessibility](accessibility.md). | [Figma](https://www.figma.com/design/0GP0jfVBxCkrpufeOqn3AT/Nyansapo--Tw%C9%9Bn?node-id=103-6188) |
