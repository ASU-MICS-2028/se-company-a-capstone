---
issue: 76
title: "Offline staff board: merge tickets and actions after an outage"
workstream: backend
owner: Joseph Etse (backend build, moved from Eric in Sprint 4 planning); Eric Sunu (contract and decision)
status: done
milestone: M2 Core demo
depends_on: "#50 (PR #70), #47 (PR #62)"
---

# Offline staff board: merge tickets and actions after an outage

Issue: [#76](https://github.com/ASU-MICS-2028/se-company-a-capstone/issues/76). Part of [#8](https://github.com/ASU-MICS-2028/se-company-a-capstone/issues/8). The board side is Kobina's (#10), designed in [PR #77](https://github.com/ASU-MICS-2028/se-company-a-capstone/pull/77).

## Goal

When the clinic's internet comes back, the staff board sends what staff did offline, and the backend takes it without calling the wrong patient, losing real times, reopening yesterday's tickets or texting from a stale queue.

## Done when

- [x] A short design (decision file) covers each gap in the issue: [the backend's rules](../decisions/2026-12-01-offline-replay-backend-rules.md), with Kobina's [board design](../decisions/2026-11-30-offline-staff-board-works-from-a-local-copy-and-replays-on-reconnect.md) (#77). Ticket numbers: offline walk-ins take 901 to 999 and the cloud stops at 900. Real times: `occurredAt`. Conflicts: a refused replay answers 409 with the ticket, and a walk-in whose phone already holds a ticket gets the contract's 409 naming it; the board lists both (board design, point 6). Outages over 24 hours: a tap counts only on its own service day (board design, points 4 and 8), and a tap from an earlier day answers 409 `day-closed`. Midnight close: the same `day-closed` rule. Joseph built it in #95.
- [x] The contract gets the fields and endpoint it needs (v0.2.1, first pull request).
- [x] A new migration gets the columns and table (`0003`, Joseph's #95). The data model doc has the same lines (#104).
- [x] A test replays a batch of offline actions and checks the queue, the times and the log (`test_an_outage_replayed_in_order_and_then_replayed_again`).
- [x] Kobina agrees the board side (#10) can follow it. PR #102 (merged 6 Dec) set his board design to `accepted`, matching contract v0.2.1.

## Steps

1. **Contract v0.2.1** (this pull request): `occurredAt`, `POST /tickets/{ticketId}/call`, offline `id` and `code` on `createTicket`, the conflict 409 with the ticket, `pending` on the events poll, `boardLastSeenAt` and `textsHeldSince`, two event types. Lint with Redocly.
2. **Backend** (after #70 and #62 merge): migration `0003`, the rules in `app/queue.py`, the endpoint, tests for each rule (future and early `occurredAt`, a replay after midnight, a taken code, a repeated `id`, the 409 body, the hold starting and ending).
3. **Replay test**: a batch of offline taps sent in order, then the queue, the step times and the event log checked.
4. **Worker** (#52): skip new "come now" texts while held.

## How it is tested

- Step 1: `redocly lint`, and the new schemas checked with a JSON Schema validator against good and bad examples (a code of 900 or 047, a code without an id, an extra field).
- Steps 2 and 3: pytest against PostgreSQL 16, as for #50. Each new test is shown failing without its code.

## Inputs and outputs

- **Uses:** Kobina's design (#77), Joseph's #62 review, the clinic-first decision, the midnight decision.
- **Produces:** contract v0.2.1, one decision, then migration `0003`, the endpoint and tests.
