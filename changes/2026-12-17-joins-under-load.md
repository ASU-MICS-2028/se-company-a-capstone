---
title: Shared addresses are not refused, retries are free, and the learned model predicts on one thread everywhere
date: 2026-12-17
owner: Joseph Etse
contributors: none
issue: "#30"
pr: "#177"
ai_used: yes
---

# Shared addresses are not refused, retries are free, and the learned model predicts on one thread everywhere

## What changed

Fixes issues 7 and 8 of the simulated-users run (`experiment/simulated-users/README.md`, #174).

- **Issue 7, shared addresses.** Web joins per client address go from 60 to 300 an hour, as high as a clinic's whole web day, with a new flood guard of 30 a minute (`TWEN_WEB_JOINS_PER_ADDRESS_PER_MINUTE`). Why the numbers: [decision](../decisions/2026-12-17-a-shared-address-gets-a-whole-web-day.md). The VM already passes each patient's real address through Caddy (`FORWARDED_ALLOW_IPS` in `deploy/compose.yaml`): in the API's log for the last two hours, all 114 requests came from client addresses and none from Caddy's network, so nothing changed there.
- **Issue 8, retries.** A retried join was already safe: the same Idempotency-Key gives back the same ticket, and a second ticket for the same phone is refused by the database's one-active-ticket-per-phone index. What was wrong is that a retry of an answered join still counted against the limits, so a patient whose reply was lost could get a 429 instead of their ticket. Now it doesn't count. New tests: two copies of one join at once give one ticket, and a retry of an answered join is never refused.
- **Issue 8, the 27 s wait.** Nearly all of it was scikit-learn's prediction running on every core (OpenMP). One prediction took about 50 ms that way and 1.5 ms on one thread, and the join makes its prediction while it holds the clinic lock. The Docker image on the VM already sets `OMP_NUM_THREADS=1`; the local stack in #174 did not, so its 27 s was the local stack, not the VM. `backend/app/predictor.py` now sets it before scikit-learn loads, so every way of starting the API behaves the same. With the prediction at about 1.5 ms, the work inside the lock is small, so the lock itself is unchanged.

## Before and after

`experiment/simulated-users/ramp.mjs ramp` against one uvicorn process and PostgreSQL 16 in Docker, on an Apple M3 laptop (8 cores, 24 GB), not the 1-vCPU VM. Limits raised for the ramp. Web joins sent at once, in milliseconds:

| At once | Before, as #174 ran it: p50 / max | Before, with the VM's `OMP_NUM_THREADS=1`: p50 / max | After (this PR, nothing set): p50 / max |
|---|---|---|---|
| 10 | 449 / 924 | 80 / 115 | 87 / 141 |
| 100 | 5,347 / 11,218 | 341 / 620 | 340 / 620 |
| 300 | 13,854 / 27,513 | 997 / 1,813 | 951 / 1,747 |

Ticket-page reads at 300 at once: 7,299 / 13,767 before, 568 / 1,046 after. USSD steps at 300 dials: 819 / 22,502 before, 298 / 2,321 after. No errors at any level in any run.

## Who did what

| Person | Part |
|---|---|
| Joseph Etse | Asked for every issue from the simulated run to be fixed |

## AI use

| Part of the change | Tool | What the AI did |
|---|---|---|
| Limits, retry handling, the one-thread setting and tests | Claude Code | Traced the limiter, the retry path and the lock, measured where the time went, wrote the change and four tests |
| Before and after runs, the decision and this note | Claude Code | Ran the ramp three times on a throwaway local stack, checked the VM's access log for real client addresses (counts only, no addresses printed), and wrote both files |

## How to check it

From `backend/`: `pytest -q tests/test_web.py`. For the numbers, start a stack with the limits raised (`experiment/simulated-users/README.md`) and run `node experiment/simulated-users/ramp.mjs ramp`.
