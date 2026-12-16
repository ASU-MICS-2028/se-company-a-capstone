---
title: A malformed shared USSD request no longer puts the caller's phone number in the log
date: 2026-12-16
owner: Eric Sunu
contributors: none
issue: "#140"
pr: "#PRNUM"
ai_used: yes
---

# A malformed shared USSD request no longer puts the caller's phone number in the log

## What changed

When the shared gateway posts a body that doesn't fit, such as `phone` as a number instead of text, the patient still
gets the apology and the API still logs the failure. The log line no longer repeats the value it was given.

## Why

Pydantic, the library that checks the body, quotes the bad value in its error, and `POST /ussd/shared` logs that error.
So a full phone number could reach the API log. Phone numbers belong only in the database, where the worker removes old
ones (#107). Found while reviewing #123. It is the same kind of leak as the Nalo one fixed in #116.

## Who did what

| Person | Part |
|---|---|
| Eric Sunu | Owner of the backend; asked for the review that found it |

## AI use

| Part of the change | Tool | What the AI did |
|---|---|---|
| `SharedStep` in `backend/app/ussd_api.py` | Claude Code | Found the leak with a probe test, and added the one setting that hides the value (`hide_input_in_errors`) |
| The new test in `backend/tests/test_shared_ussd.py` | Claude Code | Wrote it, and showed it fails without the fix |
| This file | Claude Code | Wrote it |

## How to check it

```bash
cd backend && pytest -q tests/test_shared_ussd.py
```

17 pass. Take `model_config` out of `SharedStep` and `test_a_phone_sent_as_a_number_is_not_written_to_the_log` fails.
