---
title: The "come now" SMS outbox and worker, sending through Nalo
date: 2026-12-09
owner: Joseph Etse
contributors: none
issue: "#52"
pr: "#110"
ai_used: yes
---

# The "come now" SMS outbox and worker, sending through Nalo

## What changed

- **Migration `0004`** adds `sms_outbox`, exactly as section 7 of the data model has it.
- **`app/worker.py`** (`python -m app.worker`), a separate process, every 2 seconds:
  - moves each `waiting` ticket with a phone to `notified` once the earliest predicted wait is within its travel time, and queues its text in the same transaction;
  - sends due texts, one claimed at a time with `skip locked`, with no transaction open during the send;
  - retries a refused send after 30 s, 1, 2 and 4 minutes, then marks it `failed`;
  - never sends a text whose patient arrived or cancelled first (data model, open question 10);
  - queues and sends nothing while the front desk board's texts are on hold (v0.2.1).
- **`app/sms.py`** sends one text through Nalo, ported from an adapter we already run. The key and sender ID (`WSB`) come from `backend/.env`, which git ignores.
- **Tickets** now report `smsStatus` and `smsUpdatedAt` from the outbox, and `holdUntil` is set when the text is first sent.
- **`scripts/demo.sh`** starts the worker with the API. The backend README has a "Come now" texts section.

## Why

The "come now" text is a Must, and step 4 of the Milestone 2 demo. Nalo replaces Africa's Talking for sending because the team has a working Nalo account and approved sender ID, and no Africa's Talking account.

## Not built yet

- **Delivery reports.** The contract's callback is in Africa's Talking's format; Nalo's differs. A text stays `sent`, never `delivered`.
- **The fault-injection count of duplicates.** Delivery is at least once: a crash after Nalo accepts a text but before our commit sends it again.

## Who did what

| Person | Part |
|---|---|
| Joseph Etse | Took #52 for the demo; chose Nalo and the sender ID; sent a live test text through `app/sms.py` |

## AI use

| Part of the change | Tool | What the AI did |
|---|---|---|
| Migration, worker, sender, tests, README and demo script change | Claude Code | Wrote them from the data model, the worker decision and the Nalo adapter in another of our apps. Ran the backend suite (230 passed), the migration down and up, and ruff |

## How to check it

From `backend/`, with PostgreSQL running: `pytest -q tests/test_worker.py tests/test_sms.py`. Nalo is faked, so no text is sent. Expect 9 passed.
