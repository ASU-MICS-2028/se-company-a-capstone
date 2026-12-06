---
title: skip locked removes the wait for the ticket, not every wait
date: 2026-11-28
owner: Eric Sunu
tags: [backend, database, concurrency, testing]
issue: "#50"
---

# skip locked removes the wait for the ticket, not every wait

## What happened

The first draft of the "two nurses call next at the same moment" test (#50) ran both nurses in one thread. Nurse A called a patient and kept her transaction open; then nurse B called next, with a one-second lock timeout, and was expected to return at once with the second patient, because `call-next` uses `for no key update skip locked`.

Before it ran, a second read of the event code showed the flaw. B would skip A's patient and take the second one, but then wait for A before it could log its event. In one thread, A can't commit while B waits, so the draft would have failed on the timeout even with correct code. It was rewritten before it was run.

## Why

Every event takes the clinic's next `seq` from one counter row (`clinics.last_event_seq`), and that row stays locked until the transaction commits. That is on purpose: it makes a higher `seq` always commit after a lower one, so the board's `after=` poll never skips an event (data model, "Event seq equals commit order"). So any two writes that log an event for the same clinic take turns at that row, whatever lock the ticket query uses.

`skip locked` only means: don't wait for the *ticket* another nurse holds. We first thought it still mattered. Some lock is needed: without any, B calls the same patient as A, as the test shows. But B still waits a few milliseconds for A's commit at the event counter, so skipping saved nothing (see the update below).

## What we do now

- Race tests run the second nurse in its own thread and check that it is still waiting while the first transaction is open, so the test proves the two really overlapped.
- **Update, 1 Dec (Joseph's review of #70):** `skip locked` was worse than useless here. It skips a ticket locked by *any* write, even a repeat tap that changes nothing, so call-next could call patient 2 before patient 1. Since every write waited at the clinic row anyway, every write now locks the clinic row **first**, and call-next waits instead of skipping ([decision](../decisions/2026-12-01-every-write-locks-the-clinic-first.md)). The lesson: before adding `skip locked`, check what else can hold the row, and whether something later in the transaction makes everyone wait anyway.
