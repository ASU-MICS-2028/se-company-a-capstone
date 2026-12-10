---
title: The patient ticket shows the place in line, and the Twi switch is hidden
date: 2026-12-10
owner: Kobina Opei Jr.
contributors: Joseph Etse (answered the three questions)
issue: "#10"
pr: "#<PR number, once open>"
ai_used: yes
---

# The patient ticket shows the place in line, and the Twi switch is hidden

## What changed

- **Web ticket page (`TicketPage.tsx`).** Under the ticket code it now says "3rd in line", using the `position` the API already sends. Nothing shows once the ticket is called or closed (the API sends no position then).
- **`lib/format.ts`.** A small `ordinal()` helper (1st, 2nd, 3rd, 11th, 21st) that matches the backend's USSD wording.
- **`travel.ts`.** The comment that said patients never see their place in line now says they do (FR04).
- **Join page (`JoinPage.tsx`).** The EN/Twi switch is hidden and the page always asks for English texts. `language.ts` and the switch in `PatientLayout.tsx` are kept, unused, so Twi can come back later.
- **Clinic chip.** The built pages never had one, so nothing to remove. `PublicTicket` is unchanged.
- **Tests.** The ticket test now expects the place in line; new tests check the exact place, that it disappears once called, that there is no Twi switch, and that an old Twi choice saved on the phone still sends English. `ordinal()` has its own test.

## Why

Joseph's answers of 10 Dec: see [the decision](../decisions/2026-12-10-patient-ticket-shows-place-in-line-no-clinic-chip-no-twi-switch.md). No restyle: that waits until after the demo.

## Who did what

| Person | Part |
|---|---|
| Joseph Etse | Answered the three questions |
| Kobina Opei Jr. | Asked the questions, reviewed the change |

## AI use

| Part of the change | Tool | What the AI did |
|---|---|---|
| Code, tests, decision and this file | Claude Code (Claude Opus 5.5) | Found the comment, wrote the place-in-line line, the `ordinal()` helper, hid the switch, and updated the tests |

## How to check it

```
cd frontend && npm ci && npx vitest run src/patient src/lib
```

All tests pass. Or run `npm run dev`, join at `/join` (no EN/Twi buttons), and the ticket page shows "Nth in line" under the code.
