---
issue: 59
title: "Web join and ticket status endpoints, rate-limited"
workstream: backend
owner: Eric Sunu
status: in-progress
milestone: M2 Core demo
depends_on: "#44, #50"
---

# Web join and ticket status endpoints

Issue: [#59](https://github.com/ASU-MICS-2028/se-company-a-capstone/issues/59). Part of [#8](https://github.com/ASU-MICS-2028/se-company-a-capstone/issues/8).

## Goal

The two public endpoints that contract v0.2 adds for the patient web page (#58), so Kobina's page (#10) can join the queue and show the ticket. No login: the page sends a phone number, a travel band and a language, gets a ticket, and polls its status link.

## Done when

- [x] `POST /clinics/{clinicId}/web-tickets` issues a `waiting` ticket on the same queue as USSD and desk tickets, with no login.
- [x] A phone with an active ticket (any channel) gets a 409 that says nothing about that ticket.
- [x] Repeating the join with the same `Idempotency-Key` returns the first ticket, not a 409.
- [x] `GET /web-tickets/{ticketId}` returns only the `PublicTicket` fields. USSD and desk ids return 404. Ticket ids are random UUIDs (v4).
- [x] Both endpoints are rate-limited (limits in config) and answer 429 with `Retry-After`.
- [x] Tests cover bad input, a second join for the same phone, a lost reply retried with its key, going over the limit, and a non-web id.

## The branch starts from #50

#70 (#50) is not merged, and the web join reuses its tables, its key handling and its ticket insert. So branch `59-web-join` starts from `50-tickets-queue-state-machine`, and its pull request targets that branch. The repository keeps branches after a merge, so GitHub will not move this pull request by itself: after #70 merges, merge `main` into `59-web-join` and run `gh pr edit 81 --base main`.

## What it builds

| File | What changed |
|---|---|
| `app/web_api.py` (new) | The two routes. Checks the input, applies the rate limits, then hands the join to the same `write()` the staff routes use. |
| `app/limits.py` (new) | A small fixed-window counter, kept in memory, and the three limits. A try can be given back. |
| `app/queue.py` | The desk ticket insert became `issue_ticket()`, shared by desk and web. New: `create_web_ticket()`, `web_ticket()`, `public_json()`, the daily cap. |
| `app/staff_api.py` | `write()` takes a scope (the staff id, or `web`) and a clinic id instead of the staff user, and never stores a 429. |
| `app/main.py` | Adds the web router, sends an error's headers (`Retry-After`) with it, and answers 503 while the database is down. |
| `tests/test_web.py` (new) | 22 tests. |

## Choices made where the contract is silent

A reviewer can disagree with any one of these:

1. **The limits**, all set by environment variables (README, "Web limits"): 60 joins an hour per client address, 5 joins an hour per phone number, 120 status reads a minute per address, and 300 web tickets a day per clinic.
2. **Rate limits run before the key is claimed.** A limited request never touches the database, so its key stays free for the retry after the wait. A try that fails because of the database is given back, so a patient tapping through an outage isn't locked out for an hour. A status read is not given back: at 120 a minute it can't lock a page out. A retry with the same key still counts, so the page (#10) should retry fewer times than the phone limit (Joseph's review of #81).
3. **A 429 is never stored under a key.** The daily cap is checked inside the transaction; its 429 rolls back the key's claim too. Otherwise the retry after midnight would replay "too many requests".
4. **The counts live in the process's memory.** That holds for one API process, which is what the demo runs. Several processes would each count on their own; then the counts move into PostgreSQL.
5. **The phone limit counts a SHA-256 of the number,** so the counter never holds phone numbers.
6. **The cap's `Retry-After` is the seconds to midnight in Accra,** when the daily count starts again.
7. **Web keys share one scope, `web`.** Each form submission makes a random key, and the stored request includes the path and every field, so a key reused with a different phone or clinic gets 422.
8. **The client address** is the one uvicorn reports. Behind a tunnel or proxy, uvicorn must trust it (README, "Behind a tunnel or proxy"), or every patient looks like the proxy and shares one limit.

## How it was checked

- `pytest -q`: 130 passed (108 before, 22 new).
- The real 201 and 200 bodies, and the 404, 409, 422 and 429 problems, were checked against the contract's `PublicTicket` and `Problem` schemas with `jsonschema`.
- Four guards were broken on purpose, one at a time, and each made a test fail: storing a 429 under its key, returning the full ticket instead of the public fields, giving desk tickets a public page, and naming the held ticket in the web 409.
- Two joins for one phone at the same moment give one 201 and one 409, never a 500.
- **503 (added 3 Dec).** With the database stopped, the API answered 500; the availability test found it (#88). It now answers 503 for any route that needs the database. On a live server with a throwaway database: stopped, 503; started again, the same key gave 201, and a second send gave the same ticket. A cancelled query is still a 500, because the database is up. A try that meets a dead database doesn't count towards the limits (a test sends six, one over the phone's limit, then joins). The contract line is in #80.

## Risks

- **Shared addresses.** Mobile networks in Ghana put many phones behind one public address. If a busy clinic's patients share one, 60 joins an hour may block real patients. The fix is to raise `TWEN_WEB_JOINS_PER_ADDRESS_PER_HOUR`; the per-phone limit and the daily cap still hold.
- **Unverified numbers** ([decision](../decisions/2026-11-24-treat-web-phone-numbers-as-unverified.md)). Someone can join with another person's number, or fill the queue with fake tickets up to the daily cap. Staff can cancel them. If it happens, the next step is an SMS code before the ticket is issued.
- **The status link is the key.** Anyone with the link sees the ticket's public fields until midnight. That is why the page shows only a masked phone.
