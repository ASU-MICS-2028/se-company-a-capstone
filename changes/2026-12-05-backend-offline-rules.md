---
title: The backend follows the offline staff board's rules from contract v0.2.1
date: 2026-12-05
owner: Joseph Etse
contributors: Eric Sunu (contract v0.2.1 and the decision it builds)
issue: "#76"
pr: "#95"
ai_used: yes
---

# The backend follows the offline staff board's rules from contract v0.2.1

## What changed

- **`occurredAt`** on every staff write except `call-next` and the settings PATCH. It sets the ticket's step times; the event keeps the server's time. More than one minute ahead, or before the ticket was issued: 422. Before today: 409 `day-closed`, with the ticket.
- **`POST /tickets/{ticketId}/call`**: calls the ticket the board chose, not the first in line.
- **Walk-ins from the board** keep the board's `id`, online too (#77: one path online and offline); the cloud numbers an online one from `B-001`. **Walk-ins made offline** also keep their `code` (`B-901` to `B-999`) and time, and stand in line by when they were made. The same `id` again answers 200 with that ticket. A code already used today answers 409 `code-taken`. The cloud's counter stops at 900.
- **Every refused move** answers 409 `ticket-conflict` with the ticket as it is now.
- **Holding texts:** the front desk board's `pending` on its events poll is recorded in a new `board_presence` table. Texts are held while it reports `pending` above 0, or has been quiet for two minutes, and resume on a poll with `pending=0`. Each hold logs `texts_held` and `texts_resumed`. `Clinic` shows `boardLastSeenAt` and `textsHeldSince`. The SMS worker (#52) asks `queue.texts_on_hold()` before each send.
- Migration `0003`; 25 new tests in `backend/tests/test_offline.py`, including one whole outage replayed twice.

## Why

Issue #76, Sprint 4 item 6 (moved from Eric to Joseph at planning). The rules are in [the backend's rules for the offline board](../decisions/2026-12-01-offline-replay-backend-rules.md) and contract v0.2.1 (#80). The paper's experiment (#92) and step 5 of Thursday's demo need them.

## Who did what

| Person | Part |
|---|---|
| Joseph Etse | Owns the build (#76); reviews and defends the change |
| Eric Sunu | Contract v0.2.1 and the decision this follows (#80) |

## AI use

| Part of the change | Tool | What the AI did | What a person checked or changed |
|---|---|---|---|
| Migration, queue rules, routes, tests, plan and README | Claude Code | Wrote them from contract v0.2.1 and the decision. Ran the 151 existing and 25 new tests (176 passed), broke ten rules one at a time and saw a test fail each time, and ran the migration down and up | Joseph read the assistant's summary of each rule |
| Walk-in `id` without `code` (found by Kobina's #97) | Claude Code | Let a walk-in that sends only the board's `id` take the cloud's next number and keep that id, with a test (176 passed). Ran #97's integration tests against it: the 8 tests pass, and its expected-to-fail walk-in test now passes | Joseph ran pytest -q on the #95 branch and saw 176 passed |

## How to check it

From `backend/`, with the database from `compose.yaml` running:

```bash
pytest -q
```

Expect `176 passed`. The new rules are tested in `tests/test_offline.py`.

The data model doc (#62) needs the same lines as migration `0003` once #62 merges.
