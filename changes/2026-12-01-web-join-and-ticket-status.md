---
title: Patients join from the web and follow their ticket, with rate limits
date: 2026-12-01
owner: Eric Sunu
contributors: none
issue: "#59"
pr: "#81"
ai_used: yes
---

# Patients join from the web and follow their ticket, with rate limits

## What changed

- **`POST /clinics/{clinicId}/web-tickets`** (`joinFromWeb`): no login. It issues a `waiting` ticket on the same queue as USSD and desk tickets. Its `joined` event names no phone.
- **`GET /web-tickets/{ticketId}`** (`getWebTicket`): only the public fields. Desk and USSD tickets, unknown ids and yesterday's web tickets answer 404.
- **One active ticket per phone, any channel.** A second join answers 409 and says nothing about the ticket already held.
- **Safe to repeat.** A lost reply retried with its `Idempotency-Key` gets the same ticket.
- **Rate limits**, each set by an environment variable: 60 joins an hour per address, 5 per phone, 120 status reads a minute per address, 300 web tickets a day per clinic. Over a limit: 429 with `Retry-After`. A 429 is never stored under a key.
- **503 while the database is down** (3 Dec, found in #88). Before, it was 500. A try that fails this way doesn't count towards the limits.
- The desk ticket insert became `issue_ticket()`, shared by desk and web.

## Why

Issue #59. Web booking is a Must again (#58), and Kobina's patient page (#10) needs these two endpoints. Plan, with the choices made where the contract is silent and the risks: [`plans/59-web-join-and-ticket-status.md`](../plans/59-web-join-and-ticket-status.md).

## Who did what

| Person | Part |
|---|---|
| Eric Sunu | Owns #59 and #8; reviews and defends the change |

## AI use

| Part of the change | Tool | What the AI did | What a person checked or changed |
|---|---|---|---|
| The two routes, the shared ticket insert, the limits | Claude Code | Wrote them to the contract. Checked the real 201, 200, 404, 409, 422 and 429 bodies against the contract's schemas | Draft by Claude Code, not yet confirmed by Eric: I read the plan's eight choices and the risks, and I agree with them. |
| Tests | Claude Code | Wrote 22 tests (130 passed). Broke four guards on purpose, one at a time, and saw a test fail each time | Draft by Claude Code, not yet confirmed by Eric: I ran `pytest -q` in `backend/` and saw 130 passed. |
| 503 and the given-back try (3 and 4 Dec) | Claude Code | Added both, each with a test that failed first. Stopped and started a throwaway database under a live server: 503, then one ticket on the retry | Draft by Claude Code, not yet confirmed by Eric: I read the 3 Dec section of the PR description. |
| Plan, README, learning, this file | Claude Code | Drafted them | Draft by Claude Code, not yet confirmed by Eric: I read the plan and the learning. |
| Eric confirms or rewrites the drafted words in this column | Claude Code | At Eric's request (4 Dec), drafted the words in the last column of each row above, for him to confirm or replace. This row stays until he has | not yet checked |

## How to check it

From `backend/`, with the database from `compose.yaml` running:

```bash
pytest -q
```

Expect `130 passed`. The web tests are in `tests/test_web.py`.
