---
issue: 50
title: "Tickets, queue and the state machine"
workstream: backend
owner: Eric Sunu
status: in-progress
milestone: M2 Core demo
depends_on: "#44, #47, #49"
---

# Tickets, queue and the state machine

Issue: [#50](https://github.com/ASU-MICS-2028/se-company-a-capstone/issues/50). Part of [#8](https://github.com/ASU-MICS-2028/se-company-a-capstone/issues/8).

## Goal

The core of the demo. Staff issue desk tickets, see the queue in calling order, call the next patient who is here, and move tickets through the states of contract v0.2. Every write is safe to repeat on a weak network, and every change lands in the event log the board polls.

## Done when

- [x] Staff create desk tickets (status `arrived`), with codes in the daily per-clinic format.
- [x] A phone has at most one active ticket per clinic across USSD, web and desk: a desk ticket for a phone already in the queue returns 409.
- [x] The queue endpoint returns tickets in calling order. `call-next` takes the first arrived ticket.
- [x] arrived, seen, no-show, cancel and override follow the v0.2 state machine. Illegal moves return 409; repeats return 200.
- [x] Every board write accepts `Idempotency-Key`, and replaying a key returns the first result.
- [x] Overrides record `actorId` and a reason.
- [x] The events feed (`/events?after=`) returns events in `seq` order.
- [x] Staff can set staff on duty.
- [x] Tests cover bad input, illegal moves, double taps, and two staff calling next at the same moment.

## Inputs and outputs

- **Uses:** contract v0.2 (`docs/architecture/openapi.yaml`, PR #55), the data model and its checked SQL (`docs/architecture/data-model.md`, PR #62), the backend scaffold (PR #65).
- **Produces:** migration `0002`, the staff endpoints below, their tests, one decision.

## Dependencies are not merged yet

#55, #62 and #65 are all open. So this branch starts from the scaffold branch (`49-backend-scaffold`) and merges in the contract branch (`44-contract-v0-2`): the contract-drift test fails if the app serves a route the contract doesn't list, and `recall` is only in v0.2. The pull request stays a draft until those three merge. If the data model changes in review, migration `0002` changes with it.

## What this issue builds, and what it leaves

| Operation | Built here |
|---|---|
| `getClinic`, `updateClinicSettings` (staff on duty, grace minutes) | yes |
| `createTicket` (desk), `getTicket`, `getQueue`, `listEvents` | yes |
| `callNext`, `markArrived`, `markSeen`, `markNoShow`, `recallTicket`, `overridePosition`, `cancelTicket` | yes |
| `setServiceStatus` | no: #54 (a Should). `Clinic.status` is null until then |
| `joinFromWeb`, `getWebTicket` | no: #59 |
| USSD and SMS callbacks, the outbox | no: #53 and #52. `smsStatus` and `holdUntil` stay null until then |
| `predictedWait` | no: #51. Null until the predictor port exists |

Tables in migration `0002`: `clinics`, `staff_users`, `ticket_counters`, `tickets`, `events` (with its append-only trigger), `idempotency_keys`. `sms_outbox` comes with #52 and `service_status` with #54, so each lands with the code that uses it.

## The state table, cell by cell

The contract's rule: a move the ticket can make is made. If the ticket is already in the target state, or has passed it on the normal path (`waiting → notified → arrived → called → seen`), the answer is 200 with the ticket unchanged. Anything else is 409. Each cell below is a test.

| Move (target) | waiting | notified | arrived | called | seen | no_show | cancelled |
|---|---|---|---|---|---|---|---|
| `arrived` (arrived) | **move** | **move** | 200 same | 200 same | 200 same | 409 | 409 |
| `seen` (seen) | 409 | 409 | 409 | **move** | 200 same | 409 | 409 |
| `no-show` (no_show) | 409 | **move** | 409 | **move** | 409 | 200 same | 409 |
| `cancel` (cancelled) | **move** | **move** | **move** | 409 | 409 | 409 | 200 same |
| `recall` (arrived) | 409 | 409 | 200 same | **move** | 409 | 409 | 409 |
| `override` (no state change) | **place** | **place** | **place** | 409 | 409 | 409 | 409 |

`call-next` is not about one ticket: it moves the first `arrived` ticket in calling order to `called`, or answers 204 if nobody has arrived.

### Choices made where the contract is silent

The contract doesn't settle these. Each is decided here, on the plain reading, so the work isn't blocked. Push back on the PR if you read it differently, and it changes.

1. **`recall` uses only half of the repeat rule.** Being in the requested state already gives 200 (a double tap finds the ticket already back at `arrived`). The other half, having passed it on the normal path, can't apply: `called` is past `arrived`, so the rule would turn every recall into a no-op. That was the reason recall isn't `/arrived`. So `recall` on `seen` is 409. One side effect: `recall` on an `arrived` ticket that was never called also answers 200 and changes nothing.
2. **A 4xx answer is stored under its `Idempotency-Key`**, like a 2xx. The contract says a repeated key returns "the first response", so a 409 replays as the same 409. Only a 401 (we don't know who is asking yet) and a request that fails validation before it reaches the queue are not stored. Both give the same answer when repeated anyway.
3. **`waitingCount` counts `waiting`, `notified` and `arrived`**, the same tickets as `position` (data model open question 4).
4. **`meanServiceMinutes`** is the mean of `calledAt` to `closedAt` over the day's last 20 `seen` tickets, or 17.5 minutes before the first consultation ends (PR #56). #51 may change how many it averages.
5. **A staff token only works for its own clinic.** A ticket or clinic of another clinic answers 404, so a token can't be used to learn what exists elsewhere.
6. **A malformed ticket id** in the path answers 404, like an unknown one. The contract lists no 422 for those routes.

## Changed after review (1 Dec)

From Joseph's and Kobina's reviews of PR #70:

- **Every write locks the clinic first, and call-next waits instead of skipping.** With `skip locked`, a repeat tap on patient 1 made call-next call patient 2 first ([decision](../decisions/2026-12-01-every-write-locks-the-clinic-first.md)).
- **Tickets close at midnight** (team decision #75). The first request after midnight, a read or a write, cancels every ticket still open from an earlier day, as a `system` event with reason `end_of_day`. So the queue, call-next and the one-phone rule only ever see today's tickets.
- **The board's list shows today's tickets only**, so asking for `seen`, `no_show` or `cancelled` doesn't return every past day (Kobina).
- **The desk refuses `+2330...`**: a Ghana number with its local 0 kept. The web join stores the same patient as `+233...`, so accepting it would allow two tickets for one person. This is stricter than the contract's E.164 rule; a 0.2.x contract note can say so.
- **A correction note of only spaces is refused** (Kobina).
- **An unexpected error answers 500 in `application/problem+json`**, with the details in the log only.
- Still true, and now said in the PR: a recall on an `arrived` ticket that was never called answers 200 and does nothing (choice 1).

## Changed after an independent check (1 Dec)

Eric asked for the PRs to be checked. A separate review agent read the code cold, ran a 25-second stress test against a live server (about 12,000 mixed requests, the midnight close forced every 1.5 s: no 5xx, no deadlock, no gaps in `seq`, nobody called twice) and found seven smaller faults. Each now has a test that failed first:

- **A database error logged the patient's phone.** SQLAlchemy puts the query's values in its error text. The engine now hides them, and the 500 handler logs the traceback ([learning](../learnings/2026-12-01-database-errors-carry-query-values-into-the-log.md)).
- **A refused move after midnight undid the midnight close it had just done**, because the close ran inside the move's savepoint. The clinic is now locked, and the old day closed, before the savepoint.
- **Stored 204 and 409 answers had no real test**: the old tests passed even with storing removed. The new ones fail that way.
- **`toPosition`, `staffOnDuty` and `graceMinutes` accepted `true`, `"1"` and `1.0`.** They are strict integers now, as the contract says.
- **A NUL character gave 500**: in a note it is now 422, and in a clinic id 404.
- **The same request spelled two ways** (a field left out, or sent as null) counted as two requests under one key. The key now hashes every field.
- **The framework's own errors** (405, unknown route) now answer in problem+json.

## Changed after the second review (3 Dec)

From Joseph's second review of PR #70:

- **A phone could still reach the log.** PostgreSQL's message lists a refused row. Every database error is now cleaned where it is raised (`hide_row_values` in `app/db.py`), and PostgreSQL's own log is set to its short form ([learning](../learnings/2026-12-01-database-errors-carry-query-values-into-the-log.md)).
- **The midnight close is stamped with the end of the ticket's own day**, not the moment of the first request next morning. The event's `at` is still the server's time, like every event's, so the paper should take the closing time from `closedAt`.
- **Every write path must call `lock_clinic` first**, the patient channels (web #59, USSD #53) and the worker included. Otherwise yesterday's open ticket would block a patient who dials in before staff arrive. `lock_clinic` says so.
- **Two locks are kept on purpose.** `staff_api.write` locks before its savepoint, so a refused move can't undo the midnight close. Each queue function also locks, to protect a caller that doesn't go through `write`.
- The clinic-first decision file moved to PR #62, which merges first and describes the same lock order.

## Steps

1. **Migration `0002`** with the six tables, copied from the data model's checked SQL. The downgrade drops all of them and the trigger function, so `test_migrations` can go down to base and back.
2. **Errors as `application/problem+json`** for our own errors and for FastAPI's validation errors, as the contract requires.
3. **Staff auth:** the bearer token is hashed with SHA-256 and looked up in `staff_users`. Missing, wrong or inactive gives 401.
4. **`Idempotency-Key`:** claim the key at the start of the transaction, store the answer at the end, replay it on a repeat, 422 on a reused key with a different request. Keys older than 24 hours count as new.
5. **Desk tickets, the ticket and the queue reads, the events feed, the clinic read.**
6. **The moves, `call-next`, `override`, `recall` and the settings PATCH.**
7. **Tests** for every cell of the table, bad input, double taps, replayed keys, and two nurses calling next at the same moment.

## How it is tested

- `pytest -q` in `backend/` against PostgreSQL 16, the same as CI. Each test empties the tables and seeds one clinic and one staff user, with a token made at run time (no token is ever committed).
- Two race tests run the second write in its own thread and check it is still waiting while the first is open. Two nurses tapping call-next get patients 1 and 2, in that order. Call-next waits for a ticket another write holds instead of skipping it. Each was run once against the old code to show it fails: with no lock both nurses called the same patient, and with `skip locked` patient 2 was called first.
- `ruff check backend`, `python3 scripts/index.py --check`, `python3 -m unittest discover -s tests`.

## Decisions

- [Write the queue's SQL by hand, with no ORM models](../decisions/2026-11-28-write-the-queue-sql-by-hand-with-no-orm-models.md) (proposed).
