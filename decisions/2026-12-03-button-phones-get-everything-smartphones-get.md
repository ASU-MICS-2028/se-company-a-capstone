---
title: Button-phone users get everything smartphone users get
date: 2026-12-03
status: accepted
deciders: Liza Aikins (Requirements and UX lead)
issue: "#5"
ai_used: yes
---

# Button-phone users get everything smartphone users get

**Accepted on 17 Dec** by Joseph Etse (Scrum Master), for the team: the code and documents on `main` follow it.

## Context

All three patients in our survey had smartphones (findings, survey section). The survey was an online form, so it could only reach people with a smartphone and data. Not finding button-phone users there does not mean the clinic has none. The literature and the proposal (§5) say many OPD patients use basic phones.

The requirements draft (PR #86) kept USSD as a Must but listed it under weak evidence. Checking what each kind of phone gets showed one gap: only the web ticket page showed when to leave home in advance.

## Decision

Anything a patient can learn or do on the web page, a patient with a button phone can learn or do through USSD and SMS, with no extra USSD screen.

| What a smartphone user gets (web) | Button phone (USSD and SMS) |
|---|---|
| Join | USSD (FR01) |
| Code, position, time range | USSD ticket and "Check my ticket" screens (FR02) |
| Cancel | USSD (FR02) |
| "Come now" text | SMS (FR09) |
| Update text when the time moves | SMS (FR31) |
| Why we want the number | First SMS (SEC12) |
| Prescriber away today | USSD menu (FR26) |
| When to leave home, in advance | **New:** USSD ticket and "Check my ticket" screens (USE05) |

For example: "END Ticket B-047. 26th in line. Expected 10:30-11:00. Leave home by 9:30. We will SMS you when to leave." (about 105 of the 160 characters).

## Options we rejected

- **Treat USSD as a Should because the survey found no button-phone users:** that would shut out the patients the online survey could not reach.
- **Add a separate USSD screen for the leave-home time:** one more step, when it fits on the existing screen.

## Consequences

- The contract's USSD menu (steps 4 and 5) describes the screen text without a leave-home time. Adding it is a wording change for the backend owner (#8) to make with the next contract version.
- Every new patient-facing feature should be checked against this table: if it is web-only, it needs a USSD or SMS equivalent, or a written reason why not.
- The paper can say how we made up for the survey only reaching smartphone users.

## AI use

Claude Code drew up the comparison table from the requirements matrix and the contract, found the leave-home gap and drafted this file. Liza asked for button-phone users to get everything and agreed to the fix.
