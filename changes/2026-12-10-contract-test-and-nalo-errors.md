---
title: The contract test checks the routers' routes again, and Nalo errors keep no phone number
date: 2026-12-10
owner: Eric Sunu
contributors: none
issue: "#116"
pr: "#<PR number, once open>"
ai_used: yes
---

# The contract test checks the routers' routes again, and Nalo errors keep no phone number

## What changed

- **`backend/tests/test_contract.py`.** Under FastAPI 0.165.0, `app.include_router` wraps each router, so `app.routes` held one `APIRoute`, `/health`. The test passed whatever the routers served. Now `api_routes()` walks into each wrapped router. A second assertion checks that every route in `app.openapi()` was found, so a future FastAPI change makes the test fail instead of passing on nothing.
- **`backend/app/sms.py`.** `scrub()` replaces any run of nine or more digits in Nalo's error text with `<number>`, before it becomes `SmsError` and reaches `sms_outbox.last_error` and the worker's log. Nalo's status codes (four digits) stay.
- **`backend/tests/test_sms.py`.** One test: a Nalo refusal that echoes the number keeps no digits of it.

## Why

Both gaps were found while checking the architecture docs against the code for #112. A contract test that checks nothing gives false confidence. The phone number must not reach any log or stored error (#53's privacy rule, and the 30-day decision).

## Who did what

| Person | Part |
|---|---|
| Eric Sunu | Owns #8 and the backend |

## AI use

| Part of the change | Tool | What the AI did |
|---|---|---|
| The route walk, the guard assertion, `scrub()`, the new test and these files | Claude Code | Found the empty route list, wrote the fixes and the test, and ran the suite. Proved each check fails without its fix: no walk (the guard fails), no scrub (the new test fails), and a route missing from the contract (the contract test fails) |

## How to check it

From `backend/`, with `DATABASE_URL` set:

```bash
pytest -q tests/test_contract.py tests/test_sms.py
```

Expect 5 passed. The whole suite: `pytest -q`, 231 passed on 10 Dec, before #114 merged.
