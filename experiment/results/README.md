# Offline board experiment: raw results (#13)

Raw per-run files and one summary table from the runs of 11–12 Dec 2026, for the analysis (rule-of-three bounds, H1–H5). This folder holds **data only**. There are no conclusions and no paper text here: the analysis and the paper are the team's to write.

- Plan, hypotheses, measures: [docs/quality/offline-board-experiment.md](../../docs/quality/offline-board-experiment.md). H1–H5 and the rule of three ("0 failures in *n* actions → 95% upper bound ≈ 3/*n*") are in its "Hypotheses and pass criteria" section, committed before these runs.
- Oracle: [docs/quality/oracle-checks.sql](../../docs/quality/oracle-checks.sql).
- Code the runs used: tag `experiment-v1` = commit `4e91a5f`, on branch `13-experiment-runs`. **The tag is on the experiment branch, not on `main`** (the plan says `main`).

## What ran

Run on 11 Dec 2026, 22:44 to 12 Dec, 01:58 GMT. Batch 1 (sizes 5 and 25, then the ablations) ran before midnight. Batch 2 (sizes 100 and 300) started at 00:03 GMT, so no run crossed the clinic's day boundary (Accra is on GMT).

| Set | Cells | Runs per cell | Tests | Passed | Failed | Staff taps (outage passes) |
|---|---|---|---|---|---|---|
| Core grid, full design | 16 (sizes 5, 25, 100, 300 × cut, lost replies, flapping, measured) | 5 | 80 | 78 | 2 | 8,952 |
| Ablations A1–A4 | 2 each (`cut-25`, `lost-replies-25`) | 5 | 40 | 40 | 0 | 1,200 |

**The 2 failed tests** (`test-status.csv`): `measured-300` run 4 (in its reference pass) and run 5 (in its outage pass). Both failed the harness's own check that the board's recorded tap time is within 1 s of the moment Playwright tapped: one tap was 3.1 s off and one 1.5 s off (`mismatches.json` in `measured-300/04-ref/` and `measured-300/05/`). Both passes finished and were exported, so their files are here and in `summary.csv` like every other run. Ablation runs skip this check by design (A3 changes the recorded time on purpose).

**Fewer taps than planned:** in `cut-100` runs 1 and 2 the script made 69 and 93 taps instead of 105. The script stops when nothing on screen can be tapped (`frontend/e2e/lib/script.ts`). `intended` in `summary.csv` is the number actually made.

Each "run" is two passes with the same seed: the outage pass (`NN/`) and a no-fault reference pass (`NN-ref/`). Each cell starts every pass on a freshly reset database.

## Files

| File | What it is |
|---|---|
| `summary.csv` | One row per outage pass (not the `-ref` passes), all folders. Columns below |
| `test-status.csv` | Playwright's result for every test (cell × run): passed or failed, time, first line of any error |
| `core/<cell>/<NN>/`, `core/<cell>/<NN>-ref/` | Raw files for one pass of the full design |
| `ablation-A1/` … `ablation-A4/` | The same, for the build with one rule switched off |
| `trace-mtn-night.csv`, `trace-mtn-night-2.csv` | The probe traces the "measured" cells replayed (see "Measured fault" below) |
| `logs/` | Playwright's console output per batch (board server errors included) |

In each pass folder:

| File | Written by | What it is |
|---|---|---|
| `taps.csv` | harness | Every action the board put in its outbox: `key,action,ticket_id,occurred_at` |
| `intended.json` | harness | What the script meant to do, tap by tap (action, ticket code shown on screen, time) |
| `board-outbox.csv` | harness | The board's outbox as it emptied |
| `mismatches.json` | harness | Intended taps with no matching outbox entry (a UI-level loss) |
| `metrics.json` | harness | Cell, seed, timings (outage start/end, outbox empty), catch-up seconds |
| `oracle.txt` | `oracle-checks.sql` | Sections 1 Lost, 2 Duplicated, 3 Conflicts, 4 Timestamp error, 5 Text holds, 6 Final state |
| `tickets.csv`, `events.csv` | database export | Final tickets and the event log. No phone numbers |

### `summary.csv` columns

Made by `scripts/experiment.py summary <folder>`. Counts are per outage pass.

| Column | Meaning |
|---|---|
| `intended` | Staff taps the script made (5 warm-up taps + the outage taps) |
| `board_mismatches` | Rows in `mismatches.json` |
| `lost`, `duplicated` | Oracle sections 1 and 2 |
| `duplicated_by_intent` | Extra events beyond the script's intended taps, per ticket and action. Use this for A1 (see limits) |
| `conflicts_expected_409`, `conflicts_shown` | Oracle section 3, and conflicts the board listed |
| `refusals_by_state_table` | Intended taps the contract's state table would refuse, replayed from `waiting` |
| `patient_cancels` | Tickets the cloud script cancelled by USSD during the pass |
| `silent_diff_intent` | Tickets whose final state differs from the script's intended taps replayed through the state table, and not shown as a conflict (patient-cancelled tickets left out) |
| `silent_diff_vs_ref` | The plan's measure: final state differs from the `-ref` pass's, by ticket code, not shown as a conflict |
| `ref_taps_differ` | Taps where the `-ref` pass tapped a different ticket than the outage pass. Explains `silent_diff_vs_ref` (see limits) |
| `ts_max_abs_s` | Oracle section 4: largest \|recorded time − tap time\| |
| `catch_up_s` | Link back → outbox empty |
| `holds`, `hold_s_total`, `hold_open_at_end` | Oracle section 5 |

## Environment

One laptop, one stack, runs one after another.

| | |
|---|---|
| Machine | Apple M3, macOS 27.2.1 |
| Browser driver | Playwright 1.63.0, Chromium (Desktop Chrome profile), Node 26.13.1 |
| Board | `vite build` + `vite preview` of `frontend/` at the tag, `/api` proxied to Toxiproxy |
| Network faults | Toxiproxy 2.12.0 in Docker 29.9.2 (`frontend/e2e/toxiproxy/compose.yaml`) |
| API | FastAPI (`backend/`, uvicorn) on Python 3.13.18. No SMS worker, no SMS provider key: nothing was texted |
| Database | PostgreSQL 17.12, a database used only for the experiment, reset before every pass |
| Cloud side | `scripts/experiment.py cloud`: USSD joins every 2–6 s (made-up numbers, never stored here) and, when `seed % 3 == 0`, 3 USSD cancels |
| Tap gap | `TWEN_GAP_MS=250` |

To repeat a run: see `frontend/e2e/README.md`, with `TWEN_FRESH_DB_CMD`, `TWEN_EXPORT_CMD` and `TWEN_CLOUD_CMD` pointed at `scripts/experiment.py fresh-db | export {run} | cloud`.

## Deviations from the plan

| # | Plan | What ran | Why |
|---|---|---|---|
| 1 | 25 runs per core cell (400) | 5 runs per cell (80) | Time: one stack on one laptop, one night. Priority order from the brief: every cell at 5 runs, then ablations, then more runs. There was no time for more runs |
| 2 | Ablations on the 25- and 100-action cells, 10 runs each | `cut-25` and `lost-replies-25` only, 5 runs each | Same |
| 3 | About one action a second | `TWEN_GAP_MS=250` (a 250 ms pause between taps, plus the time each tap takes) | Time. The three rules that depend on the real clock (two-minute hold, one-minute clock leeway, midnight) were meant for their own real-time scenarios, which did not run (row 7) |
| 4 | Measured conditions from MTN and Telecel working-day traces | MTN only, night-time samples (below). No Telecel trace yet | The probe had only run on the evening of 11 Dec |
| 5 | PostgreSQL 16, a new database per run | PostgreSQL 17.12, one experiment-only database, every table emptied and re-seeded before each pass | No Docker Postgres needed; same effect (nothing carries over between passes) |
| 6 | Cloud script: joins, cancels, a second board | USSD joins (up to 20 per outage) and, in runs where `seed % 3 == 0`, 3 USSD cancels of tickets among the first 50. No web joins, no second board | The second board is scenario S2, which did not run |
| 7 | Special scenarios S1–S9, the online-only comparison | Not run. This includes clock skew (S3) and the closed laptop / killed tab (S8, S5–S6) | Time |
| 8 | Tag `experiment-v1` on `main` | On branch `13-experiment-runs` (commit `4e91a5f`) | The ablation switches and harness fixes are not merged yet |
| 9 | One silent-difference measure (against the reference run) | Two: `silent_diff_vs_ref` (the plan's) and `silent_diff_intent` (against the script's intended taps), plus `ref_taps_differ` to read the first one | See limit 1 |
| 10 | Seed queue not specified | 150 waiting web tickets, issued 10 s apart, travel band 15–30 min | Gives the script people to act on from the first tap |

### Measured fault

The "measured" cells replay Joseph's MTN probe (`scripts/network_probe.py`, one HTTPS request every 10 s) through Toxiproxy: each slot's round trip becomes delay, split between the two directions, and a failed slot would cut the link. **These are short night-time samples, not the working day the plan asks for.**

| File | Used by | Span (GMT) | Slots | Failed | Median / max round trip |
|---|---|---|---|---|---|
| `trace-mtn-night.csv` | sizes 5 and 25 | 11 Dec 21:54–22:09 (15 min) | 70 | 0 | 207 / 575 ms |
| `trace-mtn-night-2.csv` | sizes 100 and 300 | 11 Dec 21:54 – 12 Dec 00:03 (2 h) | 754 | 0 | 199 / 11,128 ms |

No slot failed, so in these runs "measured" means **delay only, never a cut**. The board stays online through it, which is why `catch_up_s` is about 0 in those cells. The traces hold only times, status and round trip.

## Harness fixes made during the runs

All are in the branch's history before the tag. Data from before a fix was discarded, not mixed in.

1. **Distinct seeded issue times** (`bb0d797`). All 150 seeded tickets first had the same issue time, so the board's order was arbitrary and the reference pass tapped different people. Found in the pilot.
2. **Event export column** (`cae66c5`): the export read a column that does not exist (`actor_type`, now `actor`).
3. **Wait up to 60 s for the board between taps** (`3bfadeb`). Playwright's 5 s default failed lost-replies runs, where the board holds its buttons while a send waits on the dropped reply.
4. **New connection per request in the preview proxy** (`4e91a5f`). With Node's kept-alive sockets, 5 of the first 40 tests hung: the board's buttons stayed disabled for over 60 s. All 5 hangs were in **reference** passes (no fault on) right after an outage pass, which points to a socket Toxiproxy had dropped being reused by the preview server, with the board's request never answered. After the fix, 80 of 80 tests in batch 1 passed. The 40 tests from before it are not in this folder. Note for the paper's threats section: the board has no time limit on a request, so a request that never gets an answer keeps its buttons disabled.

## Known limits

1. **`silent_diff_vs_ref` mostly counts the script, not the board.** The script picks whom to tap by their place on screen. In the reference pass the board is online and sees the cloud's USSD joins and cancels; in the outage pass it does not, so the same seed can pick a neighbouring ticket. `ref_taps_differ` counts the taps where the two passes picked differently (almost every tap after the first difference in the 100 and 300 cells), and each such tap usually makes two differing tickets. `silent_diff_intent` does not depend on the reference pass. A fair vs-reference comparison would need the script to pick fixed tickets.
2. **A1 and oracle checks 1–2.** With A1 the board sends no idempotency key, so the oracle cannot match taps to events by key and reports every tap as both lost and duplicated (30 and 30 a run). Use `duplicated_by_intent` and `silent_diff_intent` for A1.
3. **A2 also loses the tap time.** "Call next" takes no `occurredAt`, so under A2 the server stamps its own time for calls: `ts_max_abs_s` rises for that reason too, not only from the rule removed.
4. **A4 ran where holds do not happen.** The text hold appeared only in the 100- and 300-action cells (outages long enough to report `pending` or go quiet for 2 min). No `cut-25` or `lost-replies-25` run held texts, even with the full design, so A4 on those cells had nothing to remove.
5. **No texts were sent.** The SMS worker was not running and no provider key was loaded. Holds are measured from the `texts_held` / `texts_resumed` events. "Come now texts sent during a hold" (H5) cannot be counted from these runs.
6. **Five runs per cell.** With *n* actions and 0 failures the rule of three gives about 3/*n*; *n* here is far smaller than the plan's 400 runs would give.
7. **One machine, one browser, one night.** Chromium only, the API and database on the same laptop as the board, so the only network faults are the ones Toxiproxy adds.
8. **The board has no time limit on a request** (harness fix 4). In these runs that showed up only through the preview proxy, and the fix is in the proxy, not the board.
9. **Walk-ins.** The script made none (`walkInShare` 0). The oracle maps `walk_in` to the `joined` event while the board logs walk-ins as `create`. That mismatch was not exercised.
