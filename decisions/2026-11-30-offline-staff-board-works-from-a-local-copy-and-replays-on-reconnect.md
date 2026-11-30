---
title: The offline staff board works from a local copy and replays its actions when the connection is back
date: 2026-11-30
status: proposed
deciders: Kobina Opei Jr. (frontend, #10), with Eric Sunu (contract and backend) to agree the contract additions
issue: "#10"
ai_used: yes
---

# The offline staff board works from a local copy and replays its actions when the connection is back

## Context

The [scope decision](2026-11-23-cut-scope-to-fit-milestone-2.md) made the offline staff board a Must on 29 Nov, because staff face power or internet cuts every week ([F11](../docs/ux/research/findings.md)). The paper's parallel availability figure also depends on it ([R4](../docs/quality/risk-register.md)). The board must keep working on one device during an outage, and the clinic's queue must come out right afterwards.

An outage at the clinic does not stop the cloud. While the board is cut off:

- USSD and web patients still join in the cloud and get ticket numbers.
- The cloud still sends "come now" texts, but it can't see who staff have called, seen or marked missed.
- Staff still serve patients and take walk-ins at the desk.

So two copies of the queue drift apart, and the board needs a way to put them back together. The [frozen contract v0.2](2026-11-24-freeze-the-api-contract-at-v0-2.md) has nothing for this yet. Kobina's freeze vote on #55 said offline would be added later as optional pieces, so nothing frozen breaks.

## Decision

The board is a **PWA** that keeps working from a **local copy** of today's queue, and **replays its actions in order** when the connection comes back.

1. **The app itself loads offline.** A service worker caches the app's files ("cache first"), so a reload during an outage still opens the board ([caching and PWAs](../knowledge/caching-and-pwa-for-poor-connectivity.md)).
2. **A local copy of the queue.** The board keeps today's tickets and log in the browser's IndexedDB, refreshed on every successful load. During an outage it shows that copy with a clear "Offline since 10:42" notice.
3. **Every staff action goes through one outbox.** Check in, call next, mark done, mark missed, recall, move up and desk tickets are each saved as a command (the [command pattern](../knowledge/command-pattern.md)) with its own idempotency key and the time it happened. The command changes the local copy at once. A sender posts the outbox to the API in order whenever it can. This is the same path online and offline, so there is one way of working to test.
4. **Replaying is safe.** Each command keeps its idempotency key, so a command sent twice (for example, the reply was lost when the network dropped) happens once ([idempotency keys](../knowledge/idempotency-keys.md)).
5. **Walk-ins get a ticket number on the device.** Offline desk tickets take numbers from a reserved block at the top of the day's range (for example `B-901` to `B-999`). That keeps the code format the contract already uses (`B-047`) and can't clash with numbers the cloud gives out.
6. **Conflicts are shown, not hidden.** If the cloud refuses a replayed command (for example, a patient cancelled by USSD during the outage), the board lists it under "Couldn't apply after the outage" for staff to sort out. Nothing is dropped silently.
7. **The cloud holds back "come now" texts while the staff board is silent.** ("The board" here always means the staff board at the front desk, not the waiting-room TV.) If the staff board hasn't been heard from for two minutes, the cloud stops sending new "come now" texts, because it no longer knows who has been called. Patients who already had their text keep their hold. Texts start again after the staff board's outbox is empty.

### What the contract needs (for Eric)

All of these are additions. None changes how v0.2 behaves for a client that doesn't use them.

| Addition | Why |
|---|---|
| An optional `occurredAt` on every staff write | The log and the paper's timings need when it happened, not when it was replayed |
| `POST /tickets/{ticketId}/call`: call this ticket | Offline, the board chose who to call. Replaying "call next" could call someone else. |
| Optional `id` (a UUID made on the device) and `code` from the reserved block on `createTicket` | A walk-in needs a number before the cloud can give one |
| The board's last-seen time on the clinic, and the "hold back texts" rule in `smsStatus` | So the cloud stops texting on stale information (point 7) |
| A 409 `problem.type` for "changed while you were offline" | So the board can list conflicts clearly (point 6) |

## Options we rejected

- **A local server at the clinic (a laptop running the backend) that syncs with the cloud:** it survives a longer outage, but it needs its own power, setup and a two-way database sync. That's too much for one person in Sprint 3.
- **A read-only board during an outage, with staff on paper:** cheap, but staff then copy everything in by hand afterwards. The survey says the board must not add data entry ([F5](../docs/ux/research/findings.md)).
- **Replaying "call next" as it is:** the cloud would pick by its own order, which includes patients who joined during the outage, so the person called on paper and in the system could differ.
- **Local ticket numbers with a different format (for example `OFF-1`):** it changes the code pattern that the USSD and SMS texts and the contract use.

## Consequences

- **Easier:** one code path for online and offline actions. The board is usable through a power cut on a charged laptop or phone. The paper can report the parallel availability figure.
- **Harder:** a desk ticket screen is now needed (the board has no "issue a ticket" button yet). The board must show the offline state, the outbox count and the conflicts list. Testing must cover cutting the network mid-action, replaying twice and conflicts.
- **Needed from Eric:** the contract additions above, as an optional v0.2 addition, before the board can replay against the real backend. Until then, the board replays against the mock, which will follow these rules.
- **Risk:** if the contract additions slip, the board still works offline against the mock, and the paper describes replay as designed but not run end to end ([R4](../docs/quality/risk-register.md)).

## AI use

Claude Code drafted this decision from the scope decision, the survey findings and the contract. Kobina read it, asked which board point 7 means and whether the board carries on from where staff left off once the internet is back, and agreed with it on 30 Nov. The status stays "proposed" until Eric agrees the contract additions.
