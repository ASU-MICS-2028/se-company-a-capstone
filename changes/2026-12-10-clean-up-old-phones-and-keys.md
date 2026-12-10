---
title: The worker removes old phone numbers and old idempotency keys
date: 2026-12-10
owner: Eric Sunu
contributors: none
issue: "#107"
pr: "#<PR number, once open>"
ai_used: yes
---

# The worker removes old phone numbers and old idempotency keys

## What changed

- **`clean_up()` in `backend/app/worker.py`.** Once an hour, starting when the worker starts, it does two things in one transaction:
  - It blanks `tickets.phone` on closed tickets whose day is more than 30 days ago. The 30 is a setting, `TWEN_PHONE_DAYS`.
  - It deletes `idempotency_keys` rows older than 24 hours.
- **Active tickets keep their phone**, because the "come now" text needs it. The database's own check already refuses a blank phone on an open web or USSD ticket.
- **`backend/tests/test_clean_up.py`** has three tests:
  - a 31-day-old closed ticket loses its phone, while a 29-day-old one and an old active one keep theirs;
  - a 25-hour-old key goes and a 23-hour-old key stays;
  - a second run finds nothing.

## Why

The [decision of 3 Dec](../decisions/2026-12-03-keep-phone-numbers-30-days-then-remove-them.md) keeps phone numbers 30 days, and the requirements say the same (NFR17). Until now nothing removed them. An idempotency key's request hash covers a join's phone number, and data model open question 7 proposed 24 hours.

## Who did what

| Person | Part |
|---|---|
| Eric Sunu | Owns #107 and the backend |

## AI use

| Part of the change | Tool | What the AI did |
|---|---|---|
| `clean_up()`, its hourly call, the three tests, the plan and this file | Claude Code | Wrote them from issue #107 and the 30-day decision. Ran ruff and the backend suite. Changed both cut-offs on purpose to check the tests catch it (2 of 3 failed), then put them back |

## How to check it

From `backend/`, with PostgreSQL running and `DATABASE_URL` set:

```bash
pytest -q tests/test_clean_up.py
```

Expect 3 passed. The whole suite: `pytest -q`, 233 passed on 10 Dec.
