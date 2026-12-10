---
title: The backend's rules for replaying the offline staff board
date: 2026-12-01
status: accepted
deciders: Eric Sunu (#8), answering Kobina Opei Jr.'s offline board design (PR #77)
issue: "#76"
ai_used: yes
---

# The backend's rules for replaying the offline staff board

**Accepted on 10 Dec (#112):** Joseph built these rules in #95 (merged 6 Dec), and Kobina's board design was accepted against them in PR #102 (merged 6 Dec).

## Context

The offline staff board is a Must since the scope decision of 29 Nov (#73). Kobina's design ([PR #77](https://github.com/ASU-MICS-2028/se-company-a-capstone/pull/77)) keeps the board working from a local copy and replays its taps in order when the connection is back. It asks the backend for five optional contract additions and four rules. Joseph's review of the data model (#62) listed the same gaps: offline walk-ins have no number, replayed taps would log the sync time, conflicts have no rule, and keys last 24 hours.

## Decision

Contract v0.2.1 adds, and the backend will build under #76:

- **`occurredAt`**, optional, on every staff write except `call-next` and the settings PATCH: a body field (`MoveInput` for the moves that had no body). It sets the ticket's step times. `Event.at` stays the server's time, so the log still shows when the server learned of it. Refused with 422 if more than **one minute** in the future (Kobina's design and mock) or before the ticket was issued. Refused with 409 and type `urn:twen:problem:day-closed` if before today's service day, so a replay can't reopen a ticket the midnight close ended ([close at midnight](2026-11-30-close-open-tickets-at-midnight.md)).
- **`POST /tickets/{ticketId}/call`**: the call-next move, on the ticket the board chose. Replaying `call-next` could call someone else.
- **Offline walk-ins**: `createTicket` takes the board's own `id` (a UUID) and `code` from 901 to 999. The cloud counter stops at 900. A second request with the same `id` answers 200 with that ticket. A code already used today answers 409.
- **Two conflict types, one body**: a move the state table refuses answers 409 with type `urn:twen:problem:ticket-conflict`. A move from a closed day answers 409 with type `urn:twen:problem:day-closed`. Both carry the ticket as it is now, so the board can show staff what changed, or mark it as from yesterday (Joseph's review of #80).
- **A stored key answers first**: the `Idempotency-Key` is looked up before any `occurredAt` check. A tap applied at 23:59 and sent again at 00:01 gets its first answer, not a 409 for something that did happen (Joseph's review of #80).
- **Holding texts, with a drain signal**: the front desk board adds `pending` (taps not yet sent) to its events poll, and that poll records it as seen. If the board was seen today and then goes quiet for two minutes, or reports `pending` above 0, the worker sends no new "come now" text. The message stays `queued`. Texts resume on the first poll with `pending=0`. The last-seen time lives in its own small table, so a poll never waits for the clinic lock that every write takes ([clinic first](2026-12-01-every-write-locks-the-clinic-first.md)). `Clinic` shows `boardLastSeenAt` and `textsHeldSince`, and each hold appends `texts_held` and `texts_resumed` events.

The version is 0.2.1, not 0.3.0: the frontend's contract test runs only for 0.2.x, and every addition is optional.

## Options we rejected

- **Five minutes of clock leeway** (Eric's first answer on #77): Kobina's design says one minute, and their mock does too since 3 Dec (it said five until then). Laptop clocks keep time well over an outage of hours, and one rule in two places would drift.
- **Resume texts on the first poll after the outage**: the board would still be replaying taps, so the cloud would text from a queue it knows is stale. That is the case the hold exists to prevent. Kobina's design says texts restart once the outbox is empty, and `pending=0` is how the cloud learns it.
- **`occurredAt` as a header**: it would fit the moves with no body, but it is data about the action, so it belongs in the body with the rest of the input.
- **A new `smsStatus` value `held`**: the board shows `smsStatus` on every ticket, so a client that doesn't know the value has nothing to show. The clinic-level fields say the same thing. The two new event types are different: the log gains types over time, and a client skips a type it doesn't know (our frontend already does). The contract now says so.
- **Replaying `call-next` as it is**: the cloud picks by its own order, which includes patients who joined during the outage.

## Consequences

- The backend build (#76) adds a migration: `ticket_counters` capped at 900, the board presence table, `texts_held` and `texts_resumed` in the events type check, and the conflict body on every 409 from a move. The data model (#62) gets the same in the same pull request.
- Until #76 is built, the backend's 409s carry no ticket and the new fields are absent. The board keeps replaying against the mock, which follows these rules, except that its `day-closed` answer doesn't carry the ticket yet.
- Only the front desk board may issue tickets offline (Kobina's point 5). Giving each device its own block is left for later.
- The quiet-for-two-minutes rule watches the front desk's laptop alone. If it is closed or asleep, texts are held for the whole clinic, even while another laptop calls patients online. That is the right trade, because the cloud can't tell asleep from offline, but staff must keep that laptop open while the clinic runs (Joseph's review of #80). If no laptop is set as the front desk's board, texts are never held.
- A long hold stalls patients at home. The events give each hold's start and end, so the paper can report how many and how long.
- A single tap that keeps failing keeps `pending` above 0, so texts stay held until it goes through. We set no time limit: after one, the cloud would text from a queue it knows is out of date. So a long hold must be visible: every board shows when texts went on hold, from `textsHeldSince` (Kobina's board, a later step). Only a tap that keeps failing with a 5xx, no network, or a 401 or 403 keeps `pending` up; any other refusal moves the tap to the board's list of taps it couldn't apply (Joseph's review of #80).

## AI use

Claude Code drafted these rules from Kobina's design, Joseph's #62 review and the contract, and wrote this file and the contract change. Eric approved the backend details in chat on 1 Dec ("Go with your suggestions.") before this file was written. He has not yet read the file itself. Eric's check, drafted by Claude Code and not yet confirmed by Eric, as three questions for him: does he agree with one minute of clock leeway, with the `pending` count, and with no time limit on held texts? Claude Code recommends yes to all three, for the reasons above. The switch from five minutes to one, and the `pending` signal, came after his approval, from checking the answer against Kobina's design. On 3 Dec Claude Code made the changes marked as coming from Joseph's review of #80, and added that the database being down answers 503 (found by Joseph in #88).
