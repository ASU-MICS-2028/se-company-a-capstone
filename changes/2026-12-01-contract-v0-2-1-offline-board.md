---
title: Contract v0.2.1, so the offline staff board can replay its taps
date: 2026-12-01
owner: Eric Sunu
contributors: none
issue: "#76"
pr: "#80"
ai_used: yes
---

# Contract v0.2.1, so the offline staff board can replay its taps

## What changed

The contract (`docs/architecture/openapi.yaml`) goes from v0.2.0 to v0.2.1. Everything added is optional:

- **`occurredAt`** on staff writes: when staff tapped. It sets the ticket's step times; `Event.at` stays the server's time. More than one minute in the future, or before the ticket was issued: 422. Before today's service day: 409 with type `day-closed`.
- **`POST /tickets/{ticketId}/call`**, so a call made offline replays as the same patient.
- **Offline walk-ins** bring their own `id` and a code from 901 to 999. The cloud now stops at 900.
- **A refused move** answers 409 with type `ticket-conflict` and the ticket as it is now.
- **Holding "come now" texts** while the front desk board is quiet or still sending taps: `pending` on the events poll, two clinic fields and two event types.
- **A stored key's answer comes first**, before any `occurredAt` check.
- **503** for any request that needs the database while it is down.

## Why

Issue #76. The offline staff board is a Must (#73), and Kobina's design (#77) asks for these additions. The rules and the options we rejected are in [the decision](../decisions/2026-12-01-offline-replay-backend-rules.md). The plan is [`plans/76-offline-staff-board-merge-backend.md`](../plans/76-offline-staff-board-merge-backend.md). The backend builds them in a second pull request.

## Who did what

| Person | Part |
|---|---|
| Eric Sunu | Owns #76 and #8; approved the backend details in chat on 1 Dec, reviews and defends the change |

## AI use

| Part of the change | Tool | What the AI did | What a person checked or changed |
|---|---|---|---|
| Contract additions | Claude Code | Wrote them from Kobina's design and Joseph's #62 review, then changed them after Joseph's review of this PR. Redocly: valid, no warnings. Checked the new schemas against good and bad examples with a JSON Schema validator | Draft by Claude Code, not yet confirmed by Eric: I read the "Offline staff board" part of the contract. |
| Decision and plan | Claude Code | Wrote them. Changed the clock leeway from five minutes to one and added `pending`, after Eric's approval, to match Kobina's design | Draft by Claude Code, not yet confirmed by Eric: I read the decision and answered its three questions. |
| Walk-in `id` without `code` (5 Dec) | Claude Code | Kobina's board-on-the-real-backend PR (#97) found that the board sends its own `id` with every walk-in, online too (#77), so the contract refused online walk-ins. Dropped `id: [code]` from `dependentRequired` and reworded `id`. Redocly: valid. Checked four examples with a JSON Schema validator: `id` alone, `id` with `code`, `code` alone (refused), neither | Joseph asked for it after Kobina's #97 found online walk-ins refused, and read the two changed lines |
| This file | Claude Code | Drafted it | Draft by Claude Code, not yet confirmed by Eric: I read it. |
| Eric confirms or rewrites the drafted words in this column | Claude Code | At Eric's request (4 Dec), drafted the words in the last column of each row above, for him to confirm or replace. This row stays until he has | not yet checked |

## How to check it

From the repository root:

```bash
pnpm --package=@redocly/cli@1.25.0 dlx redocly lint docs/architecture/openapi.yaml
```

Expect `Your API description is valid` with no warnings.
