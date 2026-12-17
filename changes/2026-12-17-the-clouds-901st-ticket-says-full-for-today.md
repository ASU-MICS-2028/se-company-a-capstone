---
title: The cloud's 901st ticket of the day says "full for today" instead of failing
date: 2026-12-17
owner: Joseph Etse
contributors: none
issue: "none (bug found by scenario S7, #13)"
pr: "#170"
ai_used: yes
---

# The cloud's 901st ticket of the day says "full for today" instead of failing

## What changed

Once the cloud has issued ticket 900 in a day, the next USSD join ends with "Sorry, the clinic is full for today.
Please come back tomorrow." A web join or an online desk ticket gets a 409 with type `urn:twen:problem:day-full`,
and the join page shows its message. Before, all three were a server error, and the USSD caller read the generic
apology. The contract is now v0.2.6 ([decision](../decisions/2026-12-17-the-clouds-901st-ticket-says-full-for-today.md)).

## Why

Scenario S7 in round 3 found it, and the paper lists it as a next step. The cause was in `issue_ticket`: the counter's
database check (1 to 900) refused the 901st number, and the function passed that error on as a 500.

## Who did what

| Person | Part |
|---|---|
| Joseph Etse | Asked for the fix |

## AI use

| Part of the change | Tool | What the AI did |
|---|---|---|
| Fix in `queue.py` and `ussd_api.py` | Claude Code | Traced the cause and wrote the fix |
| Tests | Claude Code | Wrote one test per route (desk, web, USSD), and moved an older test that relied on the 500 to another way of causing it |
| Contract, generated types, decision and this note | Claude Code | Wrote them |

## How to check it

From `backend/`, with the local database up: `pytest -q tests/test_queue.py tests/test_web.py tests/test_ussd.py -k "901st"`.
Three tests pass. The full suite: 287 passed.
