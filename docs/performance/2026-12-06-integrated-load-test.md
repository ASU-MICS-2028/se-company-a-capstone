# Speed of the integrated system (#18)

Basic performance figures for the whole system on `main`: the backend with the queue, web join, predictor and
offline rules, as the staff board and the patient page use it. Measured on 6 Dec 2026 at commit `909c278`.

This adds to the team's write-only load test of 3 Dec in
[availability and reliability](../quality/availability-and-reliability.md), which ran before the backend PRs merged.
New here: the board's own polling, a burst of 100 users, and the time until a new patient shows on the board.

## Set-up

- A cloud Linux machine, 4 vCPUs (Intel Xeon 2.3 GHz), 16 GB. PostgreSQL 16 and **one** uvicorn process.
  Locust ran on the same machine, so it took CPU from the server; a separate load machine would do better.
- A fresh database for each run. Web limits raised for the run (`TWEN_WEB_*`), as in the 3 Dec test, because the
  per-address limit would otherwise answer 429 by design.
- Load files: the team's [`locustfile.py`](../quality/locustfile.py) (patients join and read their ticket; staff
  issue a desk ticket, call next and mark seen) plus [`board_locustfile.py`](board_locustfile.py) (an open board
  reads the clinic, the day's queue and new events). A real board refreshes every 15 s; the load board every
  2 to 4 s, so each one stands for about five real boards.

## Results

Latency is in milliseconds. Throughput is requests a second over the run.

| Run | Users | Clinics | Length | Requests | Failures | Median | 95th pct | 99th pct | Throughput |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| A. Writes only (the 3 Dec run, again) | 20 | 4 | 60 s | 2,641 | 0 | 9 | 19 | 33 | 44 /s |
| B. Writes + board polling | 25 | 4 | 60 s | 2,859 | 0 | 9 | 23 | 41 | 48 /s |
| C. Burst: ramp to 100 users at 10 a second | 100 | 20 | 120 s | 16,513 | 0 | 160 | 400 | 580 | 138 /s |

Run A and B throughput is set by the users' pauses (0.5 to 1.5 s), not by the server. Run C is closer to the
server's limit on this machine.

Run B by operation:

| Operation | Requests | Median | 95th pct | 99th pct |
|---|---:|---:|---:|---:|
| `joinFromWeb` | 851 | 11 | 26 | 46 |
| `getWebTicket` | 850 | 5 | 11 | 17 |
| `createTicket` (desk) | 286 | 12 | 28 | 49 |
| `callNext` | 286 | 9 | 22 | 41 |
| `markSeen` | 286 | 9 | 23 | 33 |
| `getClinic` (board) | 100 | 6 | 17 | 45 |
| `getQueue` (board, whole day) | 100 | 16 | 34 | 56 |
| `listEvents` (board) | 100 | 7 | 23 | 34 |

Run C by operation, against the [test plan's targets](../quality/test-plan.md#performance-targets):

| Operation | 95th pct | Target | Met? |
|---|---:|---:|---|
| `createTicket` | 510 | 500 | Just over |
| `callNext` | 490 | 500 | Yes |
| `markSeen` | 510 | 500 | Just over |
| `joinFromWeb` | 380 | 2,000 | Yes |
| `getWebTicket` | 250 | 2,000 | Yes |
| Board reads (`getQueue`, `listEvents`) | 460, 440 | none set | |

### New patient to board

Playwright, two pages: a patient joins on `/join`, and the time is taken from the join's answer until the ticket's
row shows on `/staff`, which runs against the real backend. 10 joins, no other load.

- All 10 showed within **15 s** (12.4 to 14.9 s). The target is 15 s.
- The wait is set by the board's 15 s refresh, so it is anywhere from 0 to 15 s. Our samples sat near the top
  because the test's own loop fell into step with the refresh.

## What this means

- At pilot sizes (runs A and B) every answer is fast: 95 % under 30 ms, no failures. The board's polling adds
  little.
- In a burst of 100 users on one process, nothing failed, but staff actions reached the 500 ms target. For the
  demo host, run two uvicorn workers, or keep the burst figure as the upper limit of one process.
- `getQueue` returns the whole day, all statuses, so it gets slower as the day fills. It is the slowest read in run B.

## Found along the way

A first try at run C reused one database for all runs, and some clinics passed 900 tickets in a day. Ticket 901
from the cloud then answered **500 Internal error**: the database's check on the day's counter (1 to 900) fails,
and the contract does not say what the answer should be. A real OPD issues about 150 a day, so it is unlikely,
but it should be a clear 4xx problem, not a 500. Passed to the backend owners.

## Run it again

From `backend/`, with the database up and migrated:

```bash
for i in 1 2 3 4; do python -m app.seed load-$i "Load test OPD $i" B staff-load-$i; done   # note each token
TWEN_WEB_JOINS_PER_ADDRESS_PER_HOUR=1000000 TWEN_WEB_JOINS_PER_ADDRESS_PER_MINUTE=1000000 TWEN_WEB_READS_PER_ADDRESS_PER_MINUTE=1000000 \
  TWEN_WEB_TICKETS_PER_DAY=100000 uvicorn app.main:app --port 8000 &
pip install locust
TWEN_LOAD_CLINICS="load-1:<token1>,load-2:<token2>,load-3:<token3>,load-4:<token4>" \
  locust -f ../docs/quality/locustfile.py,../docs/performance/board_locustfile.py \
  --host http://localhost:8000 --headless -u 25 -r 5 -t 60s --only-summary
```

For run C, seed 20 clinics and use `-u 100 -r 10 -t 120s`, on a fresh database, so no clinic passes 900 tickets.
Never commit the tokens.
