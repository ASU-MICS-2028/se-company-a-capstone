# State diagrams: the ticket and its "come now" text

**Status:** draft for [#85](https://github.com/ASU-MICS-2028/se-company-a-capstone/issues/85), part of [#7](https://github.com/ASU-MICS-2028/se-company-a-capstone/issues/7). See the [diagram list](README.md) for the other figures and the key to "built" and "designed".

A state diagram shows the states one thing can be in and the only moves allowed between them ([state pattern](../../../knowledge/state-pattern.md)). Every rule of the queue hangs on the ticket's state: who can be called, who has a place, who gets a text. So this is the diagram to check first when a test fails or a nurse asks "why can't I do that?".

**State names.** Issue #85 says `done` and `missed`. This figure uses the contract's names (`seen`, `no_show`), because the API and the database use them; staff see Done and Missed on the board (table below).

## Figure ST-1: the ticket

**Figure ST-1:** the seven statuses of a ticket (contract v0.2.1, [`TicketStatus`](../openapi.yaml)) and the 14 moves between them. **Built**, move 3 included: the outbox worker makes it ([#52](https://github.com/ASU-MICS-2028/se-company-a-capstone/issues/52), PR #110).

**Covers:** FR02, FR05, FR09, FR10, FR11, FR12, FR13, FR14, FR15, FR17, FR21, FR25, NFR08, USE02.

```mermaid
stateDiagram-v2
    [*] --> waiting: 1. Joined by USSD or web,<br/>or a desk ticket for a patient<br/>who waits off site
    [*] --> arrived: 2. Desk ticket,<br/>the patient is here
    state "Open: holds a place in line, or is at the desk" as open {
        waiting --> notified: 3. System queues the come-now SMS
        waiting --> arrived: 4. Staff check in (came early)
        notified --> arrived: 5. Staff check in
        arrived --> called: 6. Staff call (call-next or call)
        called --> arrived: 8. Staff recall
    }
    called --> seen: 7. Staff mark seen
    notified --> no_show: 9. Staff mark missed
    called --> no_show: 10. Staff mark missed
    waiting --> cancelled: 11. Staff or patient cancel
    notified --> cancelled: 12. Staff or patient cancel
    arrived --> cancelled: 13. Staff cancel
    open --> cancelled: 14. Midnight close<br/>(system, end_of_day)
    seen --> [*]
    no_show --> [*]
    cancelled --> [*]
```

### Key for Figure ST-1

| Move | From | To | Who | API operation | Requirement |
|---|---|---|---|---|---|
| 1 | (new) | `waiting` | Patient, or records staff with `waitOffSite: true` | `ussdCallback` (#53), `joinFromWeb`, `createTicket` | FR01, FR03, FR05 |
| 2 | (new) | `arrived` | Records staff | `createTicket` | FR05 |
| 3 | `waiting` | `notified` | System: the outbox worker, once the earliest predicted wait is at or below the top of the travel band, and texts are not on hold | none: the worker (`backend/app/worker.py`, #52) | FR09 |
| 4, 5 | `waiting` or `notified` | `arrived` | Staff | `markArrived` | FR11 |
| 6 | `arrived` | `called` | Staff | `callNext` (first arrived ticket) or `callTicket` (the ticket the board chose) | FR12, FR22 |
| 7 | `called` | `seen` | Staff | `markSeen` | FR13 |
| 8 | `called` | `arrived` | Staff: the patient did not come to the desk | `recallTicket`. The ticket goes behind every ticket that is `arrived` now | FR15 |
| 9, 10 | `notified` or `called` | `no_show` | Staff only, never automatic | `markNoShow` | FR10, FR14 |
| 11, 12 | `waiting` or `notified` | `cancelled` | Staff, or the patient by USSD | `cancelTicket`, `ussdCallback` | FR02, FR17 |
| 13 | `arrived` | `cancelled` | Staff | `cancelTicket` | FR17 |
| 14 | any open status | `cancelled` | System, with reason `end_of_day` | none: the first request after midnight (Accra) runs it | FR21 |

- **Only `arrived` tickets can be called** (move 6). Tickets ahead that are `waiting` or `notified` keep their place while the patient travels. This is the [patients arrive before they are called](../../../decisions/2026-11-24-patients-arrive-before-they-are-called.md) decision.
- **The midnight close** (move 14) is the only way out of `called` other than moves 7, 8 and 10, and the only move the contract's state table does not list. It comes from the [close at midnight](../../../decisions/2026-11-30-close-open-tickets-at-midnight.md) decision. No clock job runs it: the first read or write after midnight closes every ticket from an earlier day before it does anything else (`close_previous_days` in `backend/app/queue.py`).
- **Moving a patient ahead** (`overridePosition`, FR16) changes the ticket's place, not its state, so it has no arrow.
- **"Late" is not a state.** The board shows "Late" under a `notified` ticket once `holdUntil` has passed. The ticket stays `notified` until staff decide (FR10).
- **Repeats are safe** (NFR08). A move the ticket has already made, or already passed on the normal path, answers 200 with the ticket unchanged (a double tap). A move the table forbids answers 409 with the ticket as it is now, which the offline board lists for staff (FR25). Recall is the exception: `called` is past `arrived`, but a recall is a real move every time.
- **Where it lives in code:** the `MOVES` table at the top of `backend/app/queue.py`. Tests: `backend/tests/test_queue.py` and `backend/tests/test_offline.py`.

### What staff see

The board shows five words from the prototypes instead of the contract's names ([status words decision](../../../decisions/2026-11-27-staff-board-status-words.md), USE02):

| Status | Board word |
|---|---|
| `waiting` | Booked |
| `notified` | Booked, with "Texted to come", or "Late" once `holdUntil` has passed |
| `arrived` | Arrived |
| `called` | At desk |
| `seen` | Done |
| `no_show` | Missed |
| `cancelled` | Cancelled (hidden from the default list) |

## Figure ST-2: the "come now" text

**Figure ST-2:** the life of one "come now" SMS, shown on the ticket as `smsStatus` and stored in the `sms_outbox` table. **Built** ([#52](https://github.com/ASU-MICS-2028/se-company-a-capstone/issues/52), PR #110), sending through Nalo, except moves 5 to 7: they need delivery reports, which are not built, so today a sent text stays `sent`.

**Covers:** FR09, FR20, FR24, UST07, NFR09.

```mermaid
stateDiagram-v2
    [*] --> queued: 1. Worker moves the ticket to notified<br/>and writes the outbox row, in one transaction
    queued --> queued: 2. Not sent yet. Held while the front desk board<br/>is quiet or replaying, or Nalo refused it, could not<br/>be reached or timed out (next try after 30 s, 1, 2, 4 min)
    queued --> sent: 3. Nalo accepted it<br/>(the first send sets holdUntil)
    queued --> failed: 4. The fifth try failed, or the ticket<br/>moved on first and nothing was sent
    sent --> delivered: 5. Delivery report Success<br/>(designed, not built)
    sent --> failed: 6. Delivery report Failed or Rejected<br/>(designed, not built)
    failed --> queued: 7. Retry after a failed report<br/>(designed, not built)
    sent --> [*]
    delivered --> [*]
    failed --> [*]
```

### Key for Figure ST-2

- **One text per visit.** Move 1 happens only if the ticket is still `waiting`, in the same transaction that makes it `notified` (data model, "The outbox key"). A ticket moves to `notified` at most once, so it gets at most one "come now" row.
- **At least once, so sometimes twice.** Move 2 covers a send whose answer was lost: after a timeout the worker can't tell whether Nalo sent it, so it tries again, and the patient may get two texts. The paper reports duplicates; it never promises them away (NFR09, [outbox worker decision](../../../decisions/2026-11-24-outbox-worker-is-a-separate-polling-process.md)).
- **Held texts stay `queued`** (FR24). While the front desk board is quiet for two minutes or reports taps still to send, the worker queues no new "come now" text for that clinic and sends none of its queued ones, because the cloud no longer knows who has been called. The rule is `texts_on_hold` in `backend/app/queue.py`, and the worker obeys it (PR #110).
- **Failed is final today** (move 4). A refused send is tried five times in all, then marked `failed`. A text whose patient arrived or was cancelled before it went out is marked `failed` at once and never sent (data model, open question 10). `last_error` on the outbox row says which.
- **The hold window starts at move 3**, when the text is sent, not when it is queued, so a delayed text never costs the patient time (UST07).
- **A failed text shows on the board** as "Text failed", so staff hold the place (FR20). While a text is still `queued` for a retry, the board shows the ticket as texted, because its status is already `notified`.
- **Moves 5 to 7 need delivery reports.** The contract's report route takes Africa's Talking's format, and Nalo's differs, so it was not built in PR #110. When it is built, a late report must never move a message backwards: a `Buffered` report after `Success` is ignored (contract, `smsDeliveryReport`).
