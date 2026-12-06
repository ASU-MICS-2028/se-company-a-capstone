---
title: One ticket per phone does not make a late USSD retry safe
date: 2026-12-06
owner: Eric Sunu
tags: [architecture, reliability, data]
issue: "#53"
---

# One ticket per phone does not make a late USSD retry safe

## What happened

The data model says USSD needs no session table, because a repeated request finds the phone's active ticket instead of making a second one. While building the USSD menu (#53) we tested that claim by switching off the session key (the join and cancel ran with no key) and sending steps again late. Two tests failed:

- **A late join.** Session 1 joins and gets B-001. Staff cancel it. Session 1's join step arrives again. With no key, the phone has no active ticket any more, so it issued B-002: a second ticket from one tap.
- **A late cancel.** Session 2 cancels B-001. The patient dials again and joins: B-002. Session 2's cancel step arrives again. With no key, it found the phone's active ticket, B-002, and cancelled it: a ticket the patient never asked to cancel.

## What we learned

The phone rule (one active ticket per phone per clinic) catches a retry that comes while the first ticket is still open. It does not catch one that comes after that ticket has closed, because then the rule has nothing to compare with. A late retry is rare but possible on a weak network, and the requirement (NFR08) says a repeated step never makes a second ticket or a second move.

Storing each step's first answer under a key made from the session id fixes both: the late step gets the first screen back and changes nothing. It reuses the `Idempotency-Key` table the board and the web page already use, so no session table was needed after all, only a key.

## Do this next time

When a rule is said to make retries safe, write the test where the state has moved on between the first try and the retry. Then break the guard on purpose and check the test fails.

## Related

- [Idempotency keys](../knowledge/idempotency-keys.md)
- [Event-driven consumers must be idempotent](../knowledge/event-driven-consumers-must-be-idempotent.md)
- [Data model: one active ticket per phone](../docs/architecture/data-model.md)
