---
issue: 51
title: "Predictor port with naive and M/M/c adapters"
workstream: backend
owner: Eric Sunu
status: in-progress
milestone: M2 Core demo
depends_on: "#46, #49"
---

# Predictor port with naive and M/M/c adapters

Issue: [#51](https://github.com/ASU-MICS-2028/se-company-a-capstone/issues/51). Part of [#8](https://github.com/ASU-MICS-2028/se-company-a-capstone/issues/8).

## Goal

Every ticket in the queue shows a predicted wait as a range ("39 to 66 minutes"), never one number. The backend asks one port, `predict(snapshot)`, from the [predictor interface](../docs/architecture/predictor-interface.md) (#46). Two simple adapters answer it until Henry's model is ready (#9).

## Done when

- [x] The port from the predictor interface, with a naive adapter and an M/M/c adapter.
- [x] Ticket and queue responses carry the wait range and the method that produced it.
- [x] Falls back to naive on error or timeout, and a test proves it.
- [ ] M/M/c output checked against a worked example agreed with Joseph (#12). The tests use the numbers from his review of #72; his confirmation of the Erlang B change is still needed.
- [x] A stub stands in for the learned model until #9 ships its joblib file.

## The branch starts from #59

#70 (#50) and #81 (#59) are not merged. The waits go on every ticket body, including the web page's, so branch `51-predictor-port` starts from `59-web-join`, and its pull request targets that branch.

## What it builds

| File | What changed |
|---|---|
| `app/predictor.py` (new) | The port (`QueueSnapshot`, `WaitRange`, `Predictor`), the adapters `Naive`, `MMc` and `Learned` (a stub), `predict()` with its fallback, and the queueing maths. |
| `app/queue.py` | `rates()` reads the clinic's half of a snapshot once per request. The line query also counts `arrived_ahead`. `predicted_wait()` turns a range into the contract's `WaitRange`, dated from now. |
| `tests/conftest.py` | Pins the predictor's clock for each test, so two reads of a ticket match. |
| `tests/test_predictor.py` (new) | 21 tests. |

## How it works

- **Which adapter:** `PREDICTOR=naive` (the default), `mmc` or `gbm`. An unknown name stops the app at start-up.
- **Naive:** position × mean service time ÷ staff on duty, ±25%. As in the interface doc.
- **M/M/c:** Henry's rule with Joseph's two fixes from his review of #72, and a third found here ([decision](../decisions/2026-12-01-mmc-adapter-counts-everyone-ahead.md)). Anyone ahead: wait for `position` consultations at rate c × μ. First in line and the doctors keep up: a doctor may be free (Erlang B).
- **gbm:** a stub that raises, so the naive rule answers, until #9 ships `wait_gbm.joblib`. Scikit-learn isn't added yet: Henry pins its version.
- **Fallback:** if the adapter raises, or returns a range that isn't whole minutes with 0 ≤ low ≤ high and a known method, the naive rule answers and the reason is logged.
- **Timeout:** log only, as the interface doc says. A synchronous call can't be stopped halfway, so a slow answer is still used, and a warning says how long it took.
- **Null wait:** when no staff are on duty, and for tickets with no place in line (called or closed).

## Choices made where the interface is silent

1. **The hourly counts come from tickets, not events.** A ticket issued is a `joined` event and a ticket closed as seen is a `seen` event, one for one, and the tickets table has indexes for both.
2. **The snapshot's mean service time is at least one minute.** A consultation closed seconds after the call (a demo tap-through) averages to 0.0, and M/M/c divides by it. The clinic's `meanServiceMinutes` still shows the real figure.
3. **The clock is the app's, read once per request,** so every ticket in one queue list is dated from the same moment.
4. **The Erlang quantile is cached** (4,096 entries). A board poll asks for the same few values each time.

## How it was checked

- `pytest -q` in `backend/`: 145 passed (124 before, 21 new). `ruff check backend` clean.
- Worked examples: the interface doc's naive example (26 × 5 ÷ 3 gives 32 to 55); Joseph's overloaded example (15 to 24, where Henry's first rule gives 6 to 13); Erlang B by hand for one and two doctors.
- A grid test: low and high never fall as position grows (4 staff counts, 3 service times, 6 loads up to 1.5 times capacity, positions 1 to 30). It failed on Erlang C before the change.
- Speed: M/M/c takes 2.5 ms at the 95th percentile over 1,000 random snapshots, with the cache cleared (budget 50 ms). A 150-ticket queue list takes about 0.1 s cold and almost nothing warm.
- Real `Ticket`, `PublicTicket` and queue bodies with a wait were checked against the contract with `jsonschema`.
- Nine parts of the final code were broken on purpose, one at a time, and a test failed each time: Henry's first count, the first-in-line rule used for everyone, Erlang B dropped, no range check, `arrived_ahead` counting itself, no arrivals window, no seen window, no staff check, and no mean floor.

## Risks

- **M/M/c is unscored in this form.** Joseph's 8.3-minute MAE used Erlang C at position 1. Henry's `evaluate.py` can score the Erlang B version. Until then the default stays naive.
- **Henry's baselines and the backend can drift.** They are two copies, one in each workstream's folder. The tests here pin the shared worked examples; if Henry's rule changes, the decision and these tests change with it.
