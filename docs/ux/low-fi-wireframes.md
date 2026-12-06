# Twɛn low-fidelity wireframes

**Owner:** Liza Aikins (#6). **In Figma:** the team file, page "03 Develop · low-fi wireframes" ([link](https://www.figma.com/design/0GP0jfVBxCkrpufeOqn3AT/Nyansapo--Tw%C9%9Bn)). The images below are exports from that page on 6 Dec; Figma is the version to edit.

**How these were made.** Kobina built the screens in code before the designs existed (#10), so the wireframes follow the built screens: each holds the same fields, buttons, states and words as the code. Screens with no code yet are designed from the [requirements](../requirements/requirements-matrix.md) and the [user flows](user-flows.md). The high-fidelity design (#6) keeps the same content per screen and gives it a new look, and Kobina then restyles the code to match.

**Who drew what.** Joseph Etse drew the first seven, with the wireframe kit (buttons, field, chip). Liza Aikins added the other eight on 6 Dec, using the same kit and the "Nyansapo brand" colour variables.

## Patient: web (Kwame) and USSD (Adwoa)

| Wireframe | Built? | Flow | Drawn by |
|---|---|---|---|
| ![Join page](wireframes/patient-join.png) **Join today's queue.** Phone, travel band (including waiting for a trotro or taxi), the 30-day purpose notice and consent. | Yes: `JoinPage.tsx` | 2 | Joseph |
| ![Ticket: leave home around](wireframes/patient-ticket-leave-home-around.png) **Ticket: leave home around.** | Yes: `TicketPage.tsx` | 2 | Joseph |
| ![Ticket: leave now](wireframes/patient-ticket-leave-now.png) **Ticket: leave now** (once the "come now" text has gone). | Yes | 2, 3 | Joseph |
| ![Ticket: checked in](wireframes/patient-ticket-checked-in.png) **Ticket: checked in.** | Yes | 2 | Joseph |
| ![Ticket: your turn](wireframes/patient-ticket-your-turn.png) **Ticket: it's your turn.** | Yes | 2 | Liza |
| ![Ticket: seen](wireframes/patient-ticket-seen.png) **Ticket: seen.** | Yes | 2 | Liza |
| ![Ticket: missed](wireframes/patient-ticket-missed.png) **Ticket: missed.** | Yes | 2 | Liza |
| ![Ticket: cancelled](wireframes/patient-ticket-cancelled.png) **Ticket: cancelled.** | Yes | 2 | Liza |

**USSD menu (flow 1).** Not built yet (backend, #8). Every screen is at most 160 characters including `CON` or `END` (CON08); the longest, the travel band, is 132. Screen 1b shows the "prescriber away" status (FR26, Should). Drawn by Liza.

![USSD menu, seven screens](wireframes/ussd-menu.png)

## Staff board (Comfort and records staff)

| Wireframe | Built? | Flow | Drawn by |
|---|---|---|---|
| ![Staff board, offline](wireframes/staff-board-offline.png) **Today's queue**, shown offline: the offline bar, "Couldn't apply after the outage", Call next patient, New walk-in, filters, the table with row actions, and "Logged today". | Yes: `QueuePage.tsx`, `OfflineBar.tsx` | 5, 6, 8 | Joseph |
| ![Walk-in dialog](wireframes/staff-walk-in-dialog.png) **New walk-in** (offline: code B-901). | Yes: `WalkInDialog.tsx` | 4, 8 | Joseph |
| ![Move up dialog](wireframes/staff-move-up-dialog.png) **Move up**, with a reason from the fixed list. | Yes: `MoveUpDialog.tsx` | 7 | Joseph |
| ![Mark missed, confirm](wireframes/staff-mark-missed-confirm.png) **Mark missed, confirm**: the row's buttons become "Yes, mark B-012 missed" and "Keep". | Yes: `QueuePage.tsx` | 6 | Liza |
| ![Sign in](wireframes/staff-sign-in.png) **Sign in** with a role account. The error doesn't say which of the two was wrong. | No (US16, #91) | 9 | Liza |
| ![Today's service](wireframes/staff-todays-service.png) **Today's service**: prescriber in or away, with a note patients see in the USSD menu and texts. | No (US13, Should) | 1 | Liza |

## Changes the hi-fi design should make

These are differences between the built screens and our decisions. The hi-fi design should fix them, and Kobina's code will follow.

- **Twi choices:** the join page has an English / Twi switch, and the walk-in dialog asks for the "Language for texts". Messages are English only ([decision](../../decisions/2026-12-03-english-only-twi-is-a-future-feature.md)), so both should go.
- **Leave-home time on USSD:** shown on USSD screens 3 and 4 ([decision](../../decisions/2026-12-03-button-phones-get-everything-smartphones-get.md)). The contract's menu text needs the same change (#8).
- **No language screen on USSD:** the menu starts with the clinic and service status (USE03).
