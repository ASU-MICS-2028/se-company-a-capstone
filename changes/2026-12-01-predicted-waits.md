---
title: Every ticket shows a predicted wait as a range, from the naive or M/M/c rule
date: 2026-12-01
owner: Eric Sunu
contributors: none
issue: "#51"
pr: "#82"
ai_used: yes
---

# Every ticket shows a predicted wait as a range, from the naive or M/M/c rule

## What changed

- **Every ticket in the queue now carries a predicted wait** as a range, such as 39 to 66 minutes, and the method that made it. It shows on the staff board, the ticket and the patient's web page.
- **The predictor port** from the [predictor interface](../docs/architecture/predictor-interface.md) (#46), with three adapters: naive (the default), M/M/c, and a stub for Henry's learned model (#9).
- **A fallback:** if an adapter fails or gives a bad range, the naive rule answers and the reason is logged.
- **The M/M/c rule** counts everyone ahead, and uses Erlang B for the first in line ([decision](../decisions/2026-12-01-mmc-adapter-counts-everyone-ahead.md)). With Henry's rule and Joseph's two fixes, the first in line was told 21 to 176 minutes in one example (one doctor, 17.5-minute consultations, 3 arrivals an hour).

## Why

Issue #51. The proposal promises a wait range on every ticket, and M2 shows it from the baselines. Plan: [`plans/51-predictor-port-naive-and-mmc.md`](../plans/51-predictor-port-naive-and-mmc.md).

## Who did what

| Person | Part |
|---|---|
| Eric Sunu | Owns #51 and #8; reviews and defends the change |

## AI use

| Part of the change | Tool | What the AI did | What a person checked or changed |
|---|---|---|---|
| Port, adapters, fallback, waits on tickets | Claude Code | Wrote them to the interface doc. Checked real ticket and queue bodies against the contract. M/M/c takes 2.5 ms at the 95th percentile (budget 50 ms) | Draft by Claude Code, not yet confirmed by Eric: I read the plan's "How it works" and the four choices, and I agree with them. |
| The Erlang B change | Claude Code | Found the first-in-line fault while building, proposed Erlang B, and wrote the decision | Draft by Claude Code, not yet confirmed by Eric: I read the decision and its worked examples. |
| Tests | Claude Code | Wrote 21 tests (151 passed). Broke nine parts of the code on purpose, one at a time, and saw a test fail each time | Draft by Claude Code, not yet confirmed by Eric: I ran `pytest -q` in `backend/` and saw 151 passed. |
| Plan, README, this file | Claude Code | Drafted them | Draft by Claude Code, not yet confirmed by Eric: I read the plan. |
| Eric confirms or rewrites the drafted words in this column | Claude Code | At Eric's request (4 Dec), drafted the words in the last column of each row above, for him to confirm or replace. This row stays until he has | not yet checked |

## How to check it

From `backend/`, with the database from `compose.yaml` running:

```bash
pytest -q
```

Expect `151 passed`. The predictor tests are in `tests/test_predictor.py`.
