---
title: Every write locks the clinic first, and call-next waits instead of skipping
date: 2026-12-01
status: accepted
deciders: Eric Sunu (#8), from Joseph Etse's review of PR #70
issue: "#50"
ai_used: yes
---

# Every write locks the clinic first, and call-next waits instead of skipping

**Accepted on 10 Dec:** Joseph approved the pull request that added it (#62, merged), and the code on `main` follows it: `lock_clinic` in `backend/app/queue.py`, proved by `docs/architecture/data-model-check.sh`.

## Context

The backend stack decision ([2026-11-24](2026-11-24-backend-stack-sync-fastapi-and-postgres.md), proposed) says `call-next` locks the ticket it calls with `FOR NO KEY UPDATE SKIP LOCKED`, so two nurses tapping at once call two different patients. `skip locked` means: if another transaction holds that row, take the next one instead of waiting.

Joseph's review of PR #70 found the flaw. `skip locked` skips a ticket locked by **any** write, not only by another call-next. Every move locks its ticket first, even a repeat tap that changes nothing. So while nurse A double-taps "arrived" on patient 1, nurse B's call-next calls patient 2 ahead of patient 1. A test now shows it.

It also gained nothing. Every write already waits at the clinic's row to take the next event number (the per-clinic `seq` counter, decided in #62), so the second nurse waited for the first anyway (see the learning of 28 Nov in #70).

## Decision

- **Every write locks the clinic's row first** (`select ... from clinics ... for no key update`), then the ticket. The lock order is the same for every write: the `Idempotency-Key` row, the clinic, the day's ticket counter, then the ticket. So two writes can't deadlock.
- **`call-next` takes the first arrived ticket with a plain `for no key update`**, without `skip locked`. A second nurse's tap waits for the first one's commit, then sees the first patient as called and takes the next.
- The same first step closes any ticket left open from an earlier day ([close at midnight](2026-11-30-close-open-tickets-at-midnight.md)).

## Rejected

- **Keep `skip locked` and make moves not lock when nothing changes.** It narrows the window but keeps it: a cancel or an override of patient 1 still holds the row for a moment, and call-next would still skip them.
- **Keep the old order (ticket first, clinic last).** Then call-next can't wait at the clinic before it picks a ticket, which is what makes it fair.

## Consequences

- Writes for one clinic take turns from their first statement to their commit, not only from the event append. At a few writes a second for one clinic that doesn't show. **No transaction may hold the clinic lock across a slow call**, such as the SMS provider: the outbox worker (#52) must send outside the transaction that takes it.
- The outbox worker (#52), the USSD callback (#53) and the web join (#59) follow the same order: clinic first.
- The data model (#62) and the stack decision's "one lock mode everywhere" sentence describe the old call-next. #62 is updated to match. The stack decision stays as written, and this file refines it.
- The two-nurse test still passes, and a new test checks call-next calls patient 1 while a repeat tap holds patient 1.

## AI use

Claude Code wrote this file and the change from Joseph's review. Eric's check, drafted by Claude Code and not yet confirmed by Eric: I read this decision and the test that shows the old way calling patient 2 first, and I agree that call-next should wait rather than skip.
