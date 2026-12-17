---
title: The cloud's 901st ticket of the day answers "full for today", not a server error
date: 2026-12-17
status: accepted
deciders: Joseph Etse (Scrum Master), for Eric Sunu (contract owner, #7) and Kobina Opei Jr. (frontend, #10) to confirm
issue: "none (bug found by scenario S7, #13)"
ai_used: yes
---

# The cloud's 901st ticket of the day answers "full for today", not a server error

**Accepted on 17 Dec** by Joseph Etse (Scrum Master), for the team: the code and documents on `main` follow it.

## Context

Since v0.2.1 the cloud's daily counter stops at 900, because 901 to 999 belong to the front desk's offline walk-ins.
The database enforces it with a check on `ticket_counters`. Scenario S7 in round 3 found that the 901st cloud ticket
broke that check and went out as a 500. A USSD caller got the generic apology ("Twen has a problem right now") and
a web patient got a server error. Neither learned that the clinic was simply full.

## Decision

Bump `docs/architecture/openapi.yaml` to 0.2.6. The shared issuing function turns that check into a 409 with type
`urn:twen:problem:day-full`, title "Full for today". A desk ticket made online and a web join answer that 409. A
USSD join ends with "END Sorry, the clinic is full for today. Please come back tomorrow." The front desk's offline
walk-ins (901 to 999) are not affected.

## Options we rejected

- **Raise the cap above 900:** the offline block 901 to 999 would then clash with cloud numbers.
- **Check the count before inserting:** a second query under the clinic lock that the database check already does.
- **503:** nothing is down; the day's tickets have run out, which is a conflict with the clinic's state.

## Consequences

- The web join's 409 lists two examples, so the unused `PhoneHasTicket` response is removed and
  `frontend/src/api/schema.d.ts` is regenerated. The join page already shows a 409's `detail`.
- The backend tests cover the 901st ticket on the desk, web and USSD routes.

## AI use

Claude Code found the cause, wrote the fix, the tests, the contract change and this record. Joseph asked for the fix;
Eric and Kobina have not yet reviewed it.
