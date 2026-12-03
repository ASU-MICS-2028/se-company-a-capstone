---
title: The staff board keeps working offline and sends saved taps when the connection is back
date: 2026-12-01
owner: Kobina Opei Jr.
contributors: none
issue: "#10"
pr: "#78"
ai_used: yes
---

# The staff board keeps working offline and sends saved taps when the connection is back

## What changed

- Every staff tap (check in, call next, mark done, mark missed, recall, move up) is saved on the laptop first, shown on the board at once, then sent to the API in the order it was made, one at a time, with its own idempotency key.
- With no connection the board keeps the last queue it had. A bar says "Offline since 10:42 … 2 changes waiting to send", and the log marks unsent taps "Not sent yet". When the connection is back, the bar says "Back online. 2 changes sent."
- If the API refuses a tap after an outage (for example, the patient cancelled by USSD meanwhile), it is listed under "Couldn't apply after the outage" until staff mark it sorted. Nothing is dropped silently.
- On a new day the board clears yesterday's copy. Yesterday's unsent taps are not sent; they are listed once as "from yesterday".
- "Call next patient" now picks the patient from the board's own copy and calls that ticket, so a replay calls the same person.
- The mock follows the contract additions Eric agreed on #77 (`POST /tickets/{id}/call`, `occurredAt` rules) and backend #70's repeat rules, and fails like a real network call when the browser is offline.
- After Joseph's review: if the login runs out (401 or 403), taps stay on the laptop, in order, and the bar says "Signed out. Sign in again to send 2 changes." The midnight check also runs before every send and refresh, so a board left open overnight does it too, and "today" is Accra's day (UTC), not the laptop's time zone. The mock now matches contract v0.2.1 (#80): one minute of clock leeway, log entries keep the API's own time, refused moves answer `urn:twen:problem:ticket-conflict` with the ticket, and the events poll sends `pending`.
- A one-time switch at the foot of the board, "This is the front desk", saved in that laptop's browser (Kobina's choice, 3 Dec). Only a board with it on sends `pending` on its events poll, so the cloud holds "come now" texts for the front desk alone.
- Only one tab runs the board. A second tab says "The board is open in another tab" and takes over when the first one closes, so two outboxes never send at once.

Not yet: the app opening with no internet after a reload (service worker), and offline walk-ins (B-901 to B-999).

## Why

Staff face power or internet cuts every week ([F11](../docs/ux/research/findings.md)), so the offline board is a Must ([scope decision](../decisions/2026-11-23-cut-scope-to-fit-milestone-2.md)). How it works is set in decision PR #77.

## Who did what

| Person | Part |
|---|---|
| Kobina Opei Jr. | Chose the plan (#77) and the offline rules, reviewed the change |

## AI use

| Part of the change | Tool | What the AI did | What a person checked or changed |
|---|---|---|---|
| Offline outbox, local copy, offline bar, mock changes and tests | Claude Code | Wrote the code in `frontend/src/offline/` and the board changes, 36 new tests, and this file; tried it in Chromium with the network off and on | Kobina read the summary |

## How to check it

1. In `frontend/`: `npm ci`, then `npm test`. All 175 tests should pass (one more runs once contract v0.2.1 is on `main`).
2. `npm run dev`, open `/staff`. In the browser's developer tools, Network tab, tick "Offline", then tap Check in on a patient: the red bar appears with "1 change waiting to send".
3. Untick "Offline": the bar says "Back online. 1 change sent." and the log shows the check-in.
