---
title: The data model lists the offline board's table, the 900 ceiling and the text-hold events
date: 2026-12-06
owner: Eric Sunu
contributors: none
issue: "#76"
pr: "#104"
ai_used: yes
---

# The data model lists the offline board's table, the 900 ceiling and the text-hold events

## What changed

The data model doc (`docs/architecture/data-model.md`) now matches migration `0003`, which Joseph's #95 added for the offline staff board:

- a ninth table, `board_presence`, with its own section, ERD box and field map rows (`Clinic.boardLastSeenAt`, `textsHeldSince`, the poll's `pending`);
- the cloud's daily counter stops at 900, and 901 to 999 are the front desk board's offline walk-ins;
- two clinic events with no ticket, `texts_held` and `texts_resumed`.

It also corrects the outbox section's opening, which said the SMS is never sent twice. Delivery is at least once, as the doc's own later section says, so it now says that and links it.

The check script (`docs/architecture/data-model-check.sh`) now proves the cloud's ticket 901 is refused and an offline walk-in numbered 950 fits. It runs 41 checks.

## Why

The doc says a migration change lands in the doc in the same pull request. #95 merged before #62, so it couldn't, and its PR listed the doc as left out. This is the last open box of #76's "Done when" that belongs to the backend.

## Who did what

| Person | Part |
|---|---|
| Eric Sunu | Owner of the data model (#47, #7) |

## AI use

| Part of the change | Tool | What the AI did |
|---|---|---|
| Doc and check script edits | Claude Code | Wrote them from migration `0003` and `backend/app/queue.py`. Compared the doc's SQL with the constraints in a database migrated to `0003` (they match). Ran the check script: 41 PASS. Put the old 999 ceiling back on purpose and saw the new check fail, then restored it |
| Outbox wording | Claude Code | Changed the opening sentence to at least once, after the diagrams work flagged the clash with the doc's own later section |
| Plan line and this file | Claude Code | Drafted them |

## How to check it

```bash
DATABASE_URL=postgresql://postgres:postgres@localhost:5433/postgres sh docs/architecture/data-model-check.sh
```

Every line should start with PASS (41 of them), and the last line should read `--- 0 failed`.
