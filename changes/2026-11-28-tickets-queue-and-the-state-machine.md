---
title: Desk tickets, the queue, call-next and the ticket moves
date: 2026-11-28
owner: Eric Sunu
contributors: none
issue: "#50"
pr: "#70"
ai_used: yes
---

# Desk tickets, the queue, call-next and the ticket moves

## What changed

The backend now runs the staff board's side of contract v0.2, against PostgreSQL:

- **Migration `0002`:** the tables `clinics`, `staff_users`, `ticket_counters`, `tickets`, `events` (append-only, enforced by a trigger) and `idempotency_keys`, copied from the data model's checked SQL (PR #62). `sms_outbox` and `service_status` come with #52 and #54.
- **Staff endpoints:** `createTicket` (desk), `getTicket`, `getQueue`, `callNext`, `markArrived`, `markSeen`, `markNoShow`, `recallTicket`, `overridePosition`, `cancelTicket`, `listEvents`, `updateClinicSettings` (staff on duty, grace minutes), and the public `getClinic`.
- **Safe to repeat:** every staff write takes `Idempotency-Key`. A repeat returns the first answer, a reused key on a different request gets 422, and keys older than 24 hours are claimed afresh. A move the ticket already made returns 200 unchanged, even without a key.
- **Staff tokens** are checked by their SHA-256, and only work for their own clinic. `python -m app.seed` makes a clinic and a staff user and prints the token once.
- **Errors** use `application/problem+json`, including FastAPI's own validation errors.
- **Tests:** 99 new ones in `tests/test_queue.py`, 108 in total. They include all 42 cells of the state table.
- **After review (1 Dec):** every write locks the clinic first and call-next no longer skips a locked ticket ([decision](../decisions/2026-12-01-every-write-locks-the-clinic-first.md)); tickets still open from an earlier day are closed by the first request after midnight (decision #75); the board's list shows today's tickets only; the desk refuses `+2330...`; a correction note of only spaces is refused; unexpected errors answer 500 in problem+json. Details in the plan's "Changed after review" section.
- **After an independent check (1 Dec):** the engine hides query values so a phone never reaches the log; a refused move after midnight keeps the midnight close; stored 204 and 409 answers have real tests; strict integers; NUL characters refused; the key hashes every field; the framework's own errors are problem+json. Details in the plan's "Changed after an independent check" section.
- **After the second review (3 Dec):** every database error is cleaned where it is raised, so a refused row's phone reaches no log (`app/db.py`, `compose.yaml`); the midnight close is stamped with the end of the ticket's own day; `lock_clinic` says every write path must call it. Details in the plan's "Changed after the second review" section.
- Migration `0002` copies the SQL in `docs/architecture/data-model.md`, which arrives with #62. #62 merges first, as Joseph's review asks.

`predictedWait`, `smsStatus`, `holdUntil` and `Clinic.status` are null until #51, #52 and #54 exist.

## Why

Issue #50, the core of the M2 demo. The board (#10) and the integration (#18) need real endpoints. The USSD (#53), web (#59) and outbox (#52) work build on these tables. Plan: [`plans/50-tickets-queue-and-the-state-machine.md`](../plans/50-tickets-queue-and-the-state-machine.md). Decision: [write the queue's SQL by hand](../decisions/2026-11-28-write-the-queue-sql-by-hand-with-no-orm-models.md). Learning: [skip locked removes the ticket wait, not every wait](../learnings/2026-11-28-skip-locked-removes-the-ticket-wait-not-every-wait.md).

## Choices made where the contract is silent

All six are listed in the plan, so a reviewer can disagree with any one of them:

1. A recall on an `arrived` ticket is 200 unchanged, but a recall on `seen` is 409.
2. A 4xx answer is stored under its key.
3. `waitingCount` counts waiting, notified and arrived.
4. `meanServiceMinutes` averages the day's last 20 consultations, with 17.5 before the first.
5. A token of another clinic gets 404.
6. A malformed ticket id gets 404.

## Who did what

| Person | Part |
|---|---|
| Eric Sunu | Owns #50 and #8; reviews and defends the change |

## AI use

| Part of the change | Tool | What the AI did | What a person checked or changed |
|---|---|---|---|
| Migration `0002` | Claude Code | Copied the tables from the data model's SQL; ran upgrade, downgrade to base and upgrade again on PostgreSQL 16 | not yet checked |
| `app/queue.py`, `app/staff_api.py`, `app/seed.py`, the error handlers | Claude Code | Wrote them to the contract and the data model, and smoke-tested a live server with curl | not yet checked |
| Tests | Claude Code | Wrote 78 tests and ran the suite (87 passed). Removed the call-next lock to check the race test fails without it (both nurses called the same patient), then put it back | not yet checked |
| Plan, decision, learning, README, this file | Claude Code | Drafted them | not yet checked |

## How to check it

From `backend/`, with the database from `compose.yaml` running (see `backend/README.md`):

```bash
pytest -q
```

Expect `108 passed`. To see one move by hand, make a token with `python -m app.seed demo-opd "Demo OPD" B staff-demo`, start `uvicorn app.main:app`, and post a desk ticket:

```bash
curl -s -X POST localhost:8000/clinics/demo-opd/tickets -H "Authorization: Bearer <token>" -H 'Content-Type: application/json' -d '{"language":"en"}'
```

It answers 201 with code `B-001` and status `arrived`.
