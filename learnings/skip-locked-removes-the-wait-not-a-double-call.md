---
date: 2026-11-27
title: A plain lock already stops a double call, and SKIP LOCKED can skip a patient
owner: Eric Sunu
tags: [architecture, concurrency, data]
issue: "#47"
---

# A plain lock already stops a double call, and SKIP LOCKED can skip a patient

## What happened

While testing the data model (#47), we expected that without `SKIP LOCKED`, the second of two nurses tapping *call next* at once would get nobody (a wrong 204). We ran it on PostgreSQL 16 with two sessions, and that guess was wrong. A second test then showed a skip we had not expected.

## What we found

- **Without `SKIP LOCKED`,** nurse B waits until nurse A's transaction commits. PostgreSQL then re-checks B's row, sees it is no longer `arrived`, and moves on to the next arrived patient. Nobody is called twice. This relies on READ COMMITTED, PostgreSQL's default isolation level.
- **With `SKIP LOCKED`,** B skips A's locked row at once and calls the next patient without waiting.
- **`FOR UPDATE` is too strong a lock.** Saving an event that points at a ticket (a delivery report, for example) puts a light foreign-key lock on that ticket. `FOR UPDATE SKIP LOCKED` treated that as locked and called the second patient instead of the first. `FOR NO KEY UPDATE SKIP LOCKED`, the lock an ordinary `UPDATE` takes, called the first patient as it should.

## What to do

- Don't use `SKIP LOCKED` in `call-next`. Lock the clinic first and wait your turn, as `call-next` does now (#50).
- At ASERC: a plain lock is enough to avoid calling a patient twice. We tried `SKIP LOCKED` to save the second nurse a wait, and dropped it because it could call patients out of order.
- **What changed on 1 Dec:** our first advice here was `FOR NO KEY UPDATE SKIP LOCKED`. But it skips a ticket held by *any* write, even a repeat tap, so patient 2 could be called before patient 1, and the wait it removed came back at the clinic's event counter anyway (see the learning of 28 Nov in #70, and the [decision](../decisions/2026-12-01-every-write-locks-the-clinic-first.md)). Every write now locks the clinic first and call-next waits. The `FOR UPDATE` point above no longer changes the result, because a write holding that light lock also holds the clinic, and its check was removed from the script.
- The tests are in [the data model check](../docs/architecture/data-model-check.sh). The measured table is in [data-model.md](../docs/architecture/data-model.md).
