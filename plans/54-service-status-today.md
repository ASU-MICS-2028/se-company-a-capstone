---
issue: 54
title: "[BE-08] Service status today (Should)"
workstream: backend
owner: Eric Sunu
status: in-progress
milestone: M3 Final and ASERC
depends_on: "#50"
---

# Service status today

## Goal

Staff say in one step whether the prescriber is in or away today, with a short note, and patients learn it before
they travel: in the USSD menu and in the "come now" text (research finding F1, FR26, US13). It earns marks on the
backend and the user-research lines, because it answers what patients told us they need.

## Done when

- [x] `PUT /clinics/{clinicId}/status` sets prescriber in or away, with a note.
- [x] The USSD menu shows it, and SMS messages include it.
- [x] A `status_changed` event records who set it.

## Inputs and outputs

- **Uses:** the contract's `setServiceStatus`, `ServiceStatus` and `ServiceStatusInput` (built as v0.2.5), the
  `service_status` table in `docs/architecture/data-model.md`, the roles from #91, and Liza's hi-fi frames: "Today's
  service" (the board's dialog) and "USSD 1b. Menu, doctor away".
- **Produces:** the endpoint, migration `0005`'s `service_status`, the USSD line, the line in the text, and the
  board's "Change" button and dialog.

## Steps

1. Migration `0005` adds `service_status`, one row per clinic.
2. `PUT /clinics/{clinicId}/status` (nurse or admin) overwrites the row under the clinic lock and appends a
   `status_changed` event with `{prescriberIn, note}` and the staff user as `actorId`. It takes `Idempotency-Key`.
   A blank note is stored as null.
3. `GET /clinics/{clinicId}` fills `status` from the row, for today only: from midnight in Accra it is null again,
   so yesterday's "away" is never shown as today's.
4. The USSD menu's first screen adds "Doctor in today." or "Doctor away today." and as much of the note as fits,
   cut between words, so the whole screen stays within 160 GSM characters even with the longest clinic name and the
   "Please reply 1 or 2." line.
5. The "come now" text adds the same words only while the prescriber is away, as much as fits one 160-character
   text. Twi letters become plain ones and other characters outside the GSM alphabet are dropped, as for the clinic
   name, so the text never switches to Unicode.
6. The board: the "Prescriber in today" label gets a Change button (nurse and admin), which opens the "Today's
   service" dialog: a switch, the note, and a preview of what patients will read.

## Choices

- **"Doctor", not "prescriber", for patients.** The Figma USSD frames say "Doctor in today" and "Doctor away today":
  the word patients use. Staff see "Prescriber" on the board, the clinic's own word.
- **Today only.** The row keeps `updated_at`; reading it checks it is today's. No midnight job.
- **The text says it only when away.** "Doctor in today" in every text would cost room and tell the patient nothing
  new at the moment they are called.
- **Online only on the board.** The change is sent at once, not through the offline outbox. Offline, the dialog says
  it needs the connection. It is one tap a day, and replaying a stale "away" after an outage could be wrong.

## Out of scope

- A status per prescriber or per room: one clinic, one line.
- Texting patients already in line when the status changes: only texts sent after the change carry it.

## Log

- 2026-12-16: built with #91 in one pull request (they share the migration, the roles and the contract bump).
