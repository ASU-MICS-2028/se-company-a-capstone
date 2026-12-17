# Offline board experiment: measured cells (#13, H4)

The measured cells of the plan, on 16 Dec 2026, 14:38 to 22:28 GMT, plus `measured-burst-100` runs 26 to 74 on 17 Dec 2026, about 07:28 to 09:35 GMT. They replay Joseph's MTN probe of Mon 14 Dec 14:17 to Wed 16 Dec 14:35 (15,033 checks, one every 10 s; [`../analysis/probe/probe-mtn-2026-12-14.csv`](../analysis/probe/probe-mtn-2026-12-14.csv)) through Toxiproxy: a failed check takes the link down for its slot, and a good one adds its round trip as delay.

Data only. The analysis is in [`../analysis/RESULTS.md`](../analysis/RESULTS.md). Files and columns are as in [`../results-v3/`](../results-v3/README.md).

- Code: `main` plus the two commits in this PR (branch `13-measured`). Same stack, tap gap (`TWEN_GAP_MS=250`) and cloud script as round 3.
- No SMS: no worker, no provider or gateway key, no `backend/.env`. The dry worker ran through every pass; `sent` is 0 in all 253 `dry-worker.csv` files.

## What changed in the harness for these runs

1. **The trace keeps playing while the board catches up.** Before, every fault stopped at the last tap. H4 asks for catch-up "on measured MTN conditions", so for the measured fault the link follows the trace until the outbox is empty. `catch_up_s` now counts from the later of the last tap and the moment the link last came back (metrics.json `linkUpAt`). `waitedAfterTapsMs` is the whole wait from the last tap.
2. **A new cell, `measured-burst-100`**, starts each run's replay at the first failed check of one of the trace's 15 failure runs (picked by seed), so every run has a real outage. The plan's `measured-*` cells start at a seeded point anywhere in the trace, and the trace answers about 98% of checks, so most of those runs never lose the link.
3. `measured-burst-100` replays the trace 10 times faster (`TWEN_TRACE_SPEED=10`), so a 30-min failure run lasts 3 min. Round trips are not changed. The plan's cells play at real speed.
4. The longest wait for the outbox is 60 min (was 5 min).

## What ran

| Cell | Runs | Start | Speed | Runs where the link went down | Tests passed |
|---|---|---|---|---|---|
| `measured-5` | 10 | seeded point | 1× | 0 | 10 / 10 |
| `measured-25` | 10 | seeded point | 1× | 0 | 10 / 10 |
| `measured-100` | 25 | seeded point | 1× | 1 | 23 / 25 |
| `measured-300` | 10 | seeded point | 1× | 2 | 10 / 10 (run 10 on its second try) |
| `measured-burst-100` | 72 (runs 1 to 42 and 45 to 74) | start of a failure run | 10× | 72 | 71 / 72 |

Failed and excluded tests (`test-status.csv`):

- `measured-burst-100` run 42 (reference pass): the harness's 1 s tap-time check, tap 19 2.6 s off. The outage pass logged 105 of 105 taps with 0 mismatches and a catch-up of 25.0 s; both passes' files and rows are here.
- `measured-burst-100` runs 43 and 44: the laptop slept from 08:17:45 to 08:29:57 GMT on 17 Dec, during run 43, 43-ref and run 44, so their catch-up times and tap timings are not valid. Their folders are in [`measured/measured-burst-100/excluded-laptop-sleep/`](measured/measured-burst-100/excluded-laptop-sleep/), they are not in `summary.csv` or the tables here, and runs 73 and 74 replace them.

- `measured-100` run 7 (reference pass) and run 21 (outage pass): the harness's 1 s tap-time check, 1.1 s and 2.1 s off. Both passes finished; their files and rows are here. Run 21 has no reference pass, so its `silent_diff_vs_ref` is empty.
- `measured-300` run 10, first try: it started 4.5 min before the 31-min failure run of 14 Dec 15:29, and its outbox still held 14 taps when the test stopped at its 25-min limit. With the 60-min wait (`log-measured-300-run10-again.txt`) it passed: the board waited 31.7 min for the link, then emptied its outbox 15.7 s after the link came back. Only the second try's files are here.

## Results

Totals per cell, outage passes.

| Cell | Taps | Lost | Duplicated | `silent_diff_intent` | Conflicts expected / shown | Holds | Catch-up within 60 s | Largest catch-up |
|---|---|---|---|---|---|---|---|---|
| `measured-5` | 100 | 0 | 0 | 0 | 0 / 0 | 0 | 10 / 10 | 0.02 s |
| `measured-25` | 297 | 0 | 0 | 0 | 0 / 0 | 0 | 10 / 10 | 0.01 s |
| `measured-100` | 2,580 | 0 | 0 | 0 | 5 / 5 | 1 | 25 / 25 | 33.2 s |
| `measured-300` | 2,951 | 0 | 0 | 0 | 0 / 0 | 2 | 9 / 10 | 91.7 s |
| `measured-burst-100` | 7,437 | 0 | 0 | 0 | 16 / 16 | 13 | 72 / 72 | 29.5 s |

Runs where the link went down, outside the burst cell:

| Run | Trace start | Catch-up | Wait from the last tap |
|---|---|---|---|
| `measured-100/18` | row 12,222 | 33.2 s | 44.9 s |
| `measured-300/01` | row 557 | 91.7 s | 563.6 s |
| `measured-300/10` | row 399 (14 Dec 15:24:28) | 15.7 s | 1,902.5 s |

In `measured-burst-100`, 55 runs have a catch-up of 0.02 s or less: the failure run (at 10× speed) ended before the last tap, and the board had sent its outbox by then. The other 17 runs have 20.3 to 29.5 s.

The 72 burst runs start at all 15 of the trace's failure runs, 3 to 7 runs each (`traceStartRow` in metrics.json). Runs 26 to 74 use seeds `seedFor("measured-burst-100", run)`, as runs 1 to 25 did, so every seed is new; they ran from `13-measured` at 67efe20 with `TWEN_RUN_FROM=26` (log `log-burst-26-72.txt`) and `TWEN_RUN_FROM=73` (`log-burst-73-74.txt`).

`silent_diff_vs_ref` is not 0 (`measured-5` 114, `measured-100` 20, `measured-burst-100` 202, `measured-25` 9). Many of these runs have patient cancels, which made the difference in results-v2; I have not checked each run here. The 3 `measured-5` runs with differences have no cancels. `silent_diff_intent` is 0 everywhere.
