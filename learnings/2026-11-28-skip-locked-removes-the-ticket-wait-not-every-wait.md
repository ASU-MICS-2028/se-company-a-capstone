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

`skip locked` only means: don't wait for the *ticket* another nurse holds. It still matters. Without it, B would wait for A's ticket, and without any lock at all, B calls the same patient as A (the test shows this). But B still waits a few milliseconds for A's commit at the event counter.

## What we do now

- Race tests run the second nurse in its own thread and check that it is still waiting while the first transaction is open, so the test proves the two really overlapped.
- When we say writes for one clinic happen one at a time, we mean the event append, which is held from the append to the commit. Keep work after the append short.
