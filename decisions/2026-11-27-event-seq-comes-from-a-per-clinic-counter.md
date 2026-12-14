---
title: Each clinic's events take their seq from a counter row, so seq order is commit order
date: 2026-11-27
status: accepted
deciders: Eric Sunu (#7), for review in the data model pull request
issue: "#47"
ai_used: yes
---

# Each clinic's events take their seq from a counter row, so seq order is commit order

**Accepted on 10 Dec:** Joseph approved the pull request that added it (#62, merged), and the code on `main` follows it: `append_event` in `backend/app/queue.py` takes the next number from `clinics.last_event_seq`.

## Context

The staff board refreshes by polling `GET /clinics/{clinicId}/events?after=<last seq seen>` (contract v0.2, [PR #55](https://github.com/ASU-MICS-2028/se-company-a-capstone/pull/55)). Later, the same log is meant to become the offline sync channel. So a board must never skip an event.

A unique `(clinic_id, seq)` is not enough for that. With an ordinary counter (an identity column or a PostgreSQL sequence), transaction A can take seq 5, transaction B take seq 6 and commit first, and a board that polls in between moves past 6. When A commits seq 5, that board never asks for it. The check script in [data-model.md](../docs/architecture/data-model.md) shows this happening on PostgreSQL 16.

## Decision

- Each clinic row holds `last_event_seq`. Appending an event adds 1 to it and inserts the event with the new value, in the same transaction as the change it records.
- That `update` locks the clinic row until the transaction commits, so a second append waits. A higher seq is always committed after a lower one, and seqs have no gaps.
- Appending the event is the last write of every transaction (with any outbox row). *Changed 1 Dec:* every write now locks the clinic row first, not last, so that `call-next` is fair ([decision](2026-12-01-every-write-locks-the-clinic-first.md)). The append then updates a row the transaction already holds.

## Options we rejected

- **Identity column or sequence:** numbers are handed out at the start, but transactions commit in any order, so the poll can skip an event for good.
- **`max(seq) + 1`:** two transactions read the same maximum, one fails on the primary key, and the backend has to catch the error and retry. The counter row gives the same order with a short wait instead of an error.
- **Poll by time (`at`) instead of seq:** a transaction's timestamp is when it started, not when it committed, so the same skip can happen.
- **An advisory lock per clinic:** the same effect, but one more mechanism to explain. We need a place for the number anyway, and locking that row does both jobs.
- **A separate counter table:** it behaves the same, and a column on `clinics` is one table fewer.

## Consequences

- **Every write for one clinic is serialised**: since 1 Dec from its first statement to its commit (before that, from the event append to the commit). At a few writes a second for one clinic, nobody will notice. That holds only if no transaction keeps the clinic row while it waits on something slow, such as the SMS provider, so the outbox worker sends outside the transaction that records the result.
- The ceiling: hundreds of writes a second for one clinic would queue behind this lock. Then we would switch the poll to a method that is safe without serialising writes, for example polling by transaction snapshot. Several clinics don't hit the ceiling, because each has its own counter.
- Migration `0002` (#50) creates `clinics.last_event_seq`. #50 appends events only through one function that does the `update` and the `insert` together.

## AI use

Claude Code proposed this design while drafting the data model, wrote this record, and ran the two-session test that shows both the skip and the fix. Eric's check, drafted by Claude Code and not yet confirmed by Eric: I read this decision and saw the two-session test pass in the check script, and I agree the counter row is worth the wait it adds.
