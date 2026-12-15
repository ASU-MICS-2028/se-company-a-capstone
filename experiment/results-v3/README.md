# Offline board experiment: third runs (#13)

The third set of runs, on 15 Dec 2026, 00:58 to 10:09 GMT. They cover the parts of the plan the first two sets left out, plus the extra runs asked for after the analysis (PR #129):

1. Special scenarios S1 to S8, 10 runs each, with each pass criterion checked by the script.
2. The online-only comparison board on the cut, lost-replies and flapping cells, 5 runs each.
3. Add-on from the analysis: a lost-replies cell that gives A1 a chance to fail, a scenario for A2, and A4 on 100-action cells where texts are actually held.
4. S9: real-time outages of 5, 30 and 120 min.
5. Core grid runs 6 to 10 (full design), so the 12 core cells now have 10 runs across `results-v2/` and here.

Data only. The analysis and the paper are the team's to write. Files and columns are as in the first runs ([`../results/`](../results/README.md)) and second runs ([`../results-v2/`](../results-v2/README.md)). This README lists what is new.

- Code: tag `experiment-v3`, on branch `13-results-v3` (this PR). The runs used the same code before it was rebased onto `main`. The S3 rerun used the fix in the last commit (see S3 below).
- Plan: [docs/quality/offline-board-experiment.md](../../docs/quality/offline-board-experiment.md).
- Same machine, tap gap (`TWEN_GAP_MS=250`), stack versions and cloud script as the second runs.
- **The measured cells were not run.** They wait for the MTN probe that ends Tue 15 Dec, 16:00 GMT.

## No SMS was sent

The API ran with no SMS worker and no provider key, and there is no `backend/.env`. S8 and the A4 runs need the worker's hold decisions, so they use a "dry worker" (`scripts/experiment.py dry-worker`). Every 2 s it runs the worker's own queue step and hold check, then counts the outbox rows. It never calls the send step, and that step stops at once with no key set. The `sent` column of every `dry-worker.csv` is 0 in all 50 files.

## Files

| Folder or file | What it holds |
|---|---|
| `scenarios/` | S1 to S8 and X2, full design, 10 runs each. Each run has `checks.json` (the automatic checks) and the usual export |
| `scenarios-s3-rerun/` | S3a, S3b and S3c again, 10 runs each, after the fix below |
| `online-only/` | The online-only board, 12 cells × 5 runs, with reference passes |
| `addon/lrm-full`, `lrm-A1`, `lrm-A1A2` | `lost-replies-many-25` and `-100`, 5 runs each |
| `addon/x2-A2` | X2 with A2, 5 runs |
| `addon/a4-full`, `a4-A4` | `cut-100` and `lost-replies-100` with a longer outage and the dry worker, 5 runs each |
| `s9/` | Real-time outages |
| `core-6-10/` | Core grid runs 6 to 10, full design |
| `summary.csv` | One row per outage pass for every core-grid-style batch. The new first column `batch` says which folder |
| `scenarios.csv` | One row per automatic check of every scenario run |
| `test-status.csv` | Every Playwright test, its status and its first error line |
| `logs/` | Playwright output per batch, with local paths removed |

New columns in `summary.csv`: `walk_ins` (walk-in taps), `desk_tickets` (tickets the board created) and, for runs with the dry worker, `dw_ticks_outage`, `dw_ticks_held_outage`, `dw_ticks_due_unheld_outage` and `dw_max_due_unheld_outage` (the dry worker's 2 s ticks during the outage: all, with texts held, and with texts due but not held; and the most texts due at once).

## Tests

| Batch | Passed | Failed |
|---|---|---|
| Scenarios S1 to S8 and X2 | 109 | 1 (S3c run 9, see S3) |
| S3 rerun | 30 | 0 |
| Online-only | 60 | 0 |
| `lrm-full`, `lrm-A1` | 20 | 0 |
| `lrm-A1A2` | 9 | 1 |
| X2 with A2 | 0 | 5 (the checks catch the A2 failure, see X2) |
| `a4-full`, `a4-A4` | 20 | 0 |
| S9 | 7 | 0 |
| Core runs 6 to 10 | 59 | 1 |

- `lrm-A1A2`, `lost-replies-many-100` run 4: the outage pass finished and is in `summary.csv`. The reference pass (no fault) then stopped when the "New walk-in" dialog was still open 5 s after "Issue ticket". The reference pass has no files, so that row's `silent_diff_vs_ref` is empty.
- Core `cut-300` run 8: the harness's 1 s tap-time check failed on tap 22 (1.44 s off). The pass finished and its files and row are here, as with the 3 such failures in the earlier runs.

## Special scenarios against the plan

10 runs each. A run passes when all its checks pass.

| Scenario | Plan's expected outcome | What the script checks | Runs passed |
|---|---|---|---|
| S1 | A patient cancels by USSD while the offline board marks them arrived: `ticket-conflict`, listed under "Couldn't apply after the outage" | The cancel went through, the conflict is listed once, nothing else is listed, the patient stays cancelled, the 2 other check-ins went through | 10 / 10 |
| S2 | Two boards act on one patient, one offline: one wins, the other's action is listed as a conflict | The desk calls the patient; the online room's "missed" stands; the desk lists its "done" as a conflict; the room lists nothing | 10 / 10 |
| S3a | Board clock 30 s fast: accepted | Both check-ins arrive, nothing listed | 10 / 10, rerun 10 / 10 |
| S3b | 2 min fast: refused (422) and listed | Both stay waiting, 2 listed, each says why ("future") | 10 / 10, rerun 10 / 10 |
| S3c | 5 min slow: accepted, but refused if before the ticket was issued | The old ticket arrives, the ticket issued just now stays waiting, 1 listed, it says why | 9 / 10, rerun 10 / 10 |
| S4 | Outage across midnight: yesterday's actions listed once as "from yesterday", not sent, local copy cleared | 3 listed as "From yesterday", each once, tickets still waiting, no staff events on the server | 10 / 10 |
| S5 | Page reloaded during the outage: opens offline, outbox and copy survive | Outbox has 3 after reload, the copy shows the 3 checked in, the queue is on screen, all 6 taps arrive once each | 10 / 10 |
| S6 | Two tabs: only one tab sends, nothing sent twice | The second tab waits ("The board is open in another tab") while the first holds the board, then takes over with the 3 queued taps; the first tab sent nothing (offline, then closed); each tap accepted once; 5 check-ins on the server | 10 / 10 |
| S7 | Offline walk-ins `B-901` onwards, cloud near its 900 ceiling: no code clash, cloud stops at 900 | Cloud codes ≤ 900, 5 cloud tickets (B-896 to B-900), desk codes B-901 to B-903, all codes unique, nothing listed | 10 / 10 |
| S8 | Laptop closed with actions queued: texts held from two minutes after it goes quiet, released on the first `pending=0` | Held once, reason "quiet", held 118 to 135 s after the last good `pending` poll, released within 3 s of the first `pending=0` poll, outbox empty, the dry worker never had texts due and unheld while held, nothing sent | 10 / 10 |
| X2 (new) | A2's failure: "the cloud calls a different patient than the nurse did" | See X2 | 10 / 10 full design |

S8 timings across the 10 runs: held 120.01 to 120.36 s after the last good poll, released 0.003 to 0.008 s before the harness saw the first `pending=0` poll finish (the server stamps the poll before the browser gets the reply). Each run's `hold.json` has the polls.

S7: the 6th and 7th USSD joins got "Sorry, Twen has a problem right now" (see deviations). `cloud-joins.txt` has the USSD replies, numbers removed.

### S3: the failed run and the fix

In S3c run 9 the "old" ticket was B-122. It was issued 4 min 50 s before the tap, not 25 min, so a board 5 min slow stamped the check-in before the ticket existed and the server refused it (2 listed, old ticket still waiting). The script picked the old ticket at random from B-011 to B-130, issued 3.5 to 23 min before the run. The fix (last commit) picks it from B-011 to B-060, issued 15 to 23 min before. `scenarios/S3c/09` is kept as it ran. The rerun is all 3 S3 variants, 10 runs each.

### X2: a scenario for A2

The desk checks in 3 patients and goes offline. A consulting room, online, taps "Call next" and calls the first patient. The offline desk also taps "Call next" and sees the same first patient on its screen. Then the desk reconnects.

| Check | Full design (10 runs) | A2 (5 runs) |
|---|---|---|
| Both boards called the same patient on screen | 10 | 5 |
| The called patient is still the one called | 10 | 5 |
| No other patient was called by the desk's replay | 10 | 0: the second patient was also called in every run |
| Nothing listed | 10 | 5 |

In the full design the desk's replay is "call this ticket" for a patient already called, which the server answers as a repeat (200, no new event). Under A2 the replay is "call next", which calls the next patient in line.

## Online-only board

A build switch (`VITE_ABLATE_ONLINE_ONLY`) makes a board with no offline mode: each tap is sent once. If it fails for lack of connection, the board says "Not saved: no connection. Do it again when the connection is back." and keeps nothing. Same cells, seeds and taps as the core grid. Totals over 5 outage passes per cell:

| Cell | Taps | Lost | Listed as not saved | `silent_diff_intent` |
|---|---|---|---|---|
| cut-5 | 47 | 22 | 22 | 22 |
| cut-25 | 126 | 101 | 101 | 82 |
| cut-100 | 440 | 415 | 415 | 332 |
| cut-300 | 1,152 | 1,127 | 1,128 | 732 |
| flapping-5 | 45 | 20 | 20 | 17 |
| flapping-25 | 127 | 102 | 102 | 79 |
| flapping-100 | 419 | 287 | 282 | 201 |
| flapping-300 | 1,248 | 729 | 710 | 491 |
| lost-replies-5 | 48 | 0 | 23 | 0 |
| lost-replies-25 | 123 | 0 | 98 | 0 |
| lost-replies-100 | 378 | 0 | 353 | 0 |
| lost-replies-300 | 1,144 | 0 | 1,119 | 0 |

- Taps include the 5 warm-up taps per run.
- In the lost-replies cells the server saved every tap, but the board told the nurse "not saved" for the ones whose reply was lost.
- `duplicated_by_intent` is 10 in `flapping-100` run 2, and 16 and 21 in `flapping-300` runs 4 and 5. These are not double actions. A tap the board listed as not saved is left out of the tap log, but in these runs the request had reached the server before the connection dropped. Counted against `intended.json` (every tap the script made), those 3 runs have 0 staff events beyond the taps. Example: `flapping-100/02`, B-061 checked in at 02:19:32.748, listed as not saved, saved on the server at 02:19:32.804.

## Add-on from the analysis

### A1: replies lost after the server saved, many requests

The new fault `lost-replies-many` drops the reply on about half of all requests (Toxiproxy `reset_peer`, toxicity 0.5) for the whole outage, so many board actions reach the server and lose their reply, and the board sends them again. A direct test with every reply dropped confirmed that the server saves the action before the reply is cut. 20% of taps are offline walk-ins (`TWEN_WALKIN_SHARE=0.2`). The rest are the usual check-in, call, done, missed and recall taps, with calls replayed as "call this ticket".

A1 on its own removes the key, but no other board command can do harm twice: state moves to the same state are answered as repeats, and walk-ins carry the board's own ticket id. So a third batch ran A1 and A2 together (`VITE_ABLATE_CALL_THIS_TICKET` as well), which makes calls replay as "call next" with no key.

Totals over 5 outage passes per cell. Extra events are counted against `intended.json`.

| Batch | Cell | Taps | Walk-ins (taps / tickets made) | Calls (taps / server events) | Extra staff events | `silent_diff_intent` |
|---|---|---|---|---|---|---|
| Full design | 25 | 150 | 33 / 33 | 30 / 30 | 0 | 0 |
| Full design | 100 | 516 | 105 / 105 | 92 / 92 | 0 | 0 |
| A1 | 25 | 150 | 33 / 33 | 30 / 30 | 0 | 0 |
| A1 | 100 | 516 | 105 / 105 | 92 / 92 | 0 | 0 |
| A1 + A2 | 25 | 150 | 33 / 33 | 30 / 56 | 26 calls | 19 |
| A1 + A2 | 100 | 518 | 105 / 105 | 92 / 176 | 84 calls | 70 |

Oracle checks 1 and 2 (`lost`, `duplicated` in `summary.csv`) do not work for these runs. They match on keys, so in A1 runs every tap shows as lost. They also name a walk-in `walk_in` in the tap log and `create` on the server, so in every run with walk-ins, `lost` equals the number of walk-ins. Use `duplicated_by_intent`, `walk_ins`, `desk_tickets` and the counts above.

### A4: text holds on 100-action cells

In the core grid a 100-action outage lasts about 35 s, shorter than the 2-minute quiet rule, so the text hold never starts. Here the outage taps are 1.5 s apart (`TWEN_OUTAGE_GAP_MS=1500`), so the outage lasts about 2.6 min. The warm-up and reference passes stay at 250 ms. The dry worker runs through each pass.

| Batch | Cell | Holds | Seconds held | Dry-worker ticks in the outage | Ticks held | Ticks with texts due and not held |
|---|---|---|---|---|---|---|
| Full design | cut-100 | 5 | 221 | 395 | 95 | 300 |
| Full design | lost-replies-100 | 5 | 220 | 390 | 90 | 300 |
| A4 | cut-100 | 0 | 0 | 395 | 0 | 395 |
| A4 | lost-replies-100 | 0 | 0 | 392 | 0 | 392 |

The most texts due at once was 41 (cut) and 43 (lost replies) in both batches. Lost, duplicated and `silent_diff_intent` are 0 in all 20 runs.

### Oracle check 4 (note only)

Oracle check 4 (`ts_max_abs_s`, and `oracle.txt` section 4) compares every "call" tap's time with the ticket's final `called_at`. For a recalled ticket the earlier call taps are compared with the later call, so the error looks larger than it is. The numbers here are unchanged. The analysis in PR #129 has a per-tap `server_err_s` instead.

## S9: real-time outages

Cut outages at the plan's real lengths. The outage taps are spread over the outage (`TWEN_OUTAGE_GAP_MS`); the warm-up and reference passes stay at 250 ms.

| Outage | Runs | Taps in the outage | Gap between outage taps | Outage length | Lost | Duplicated | `silent_diff_intent` | Holds | Largest catch-up |
|---|---|---|---|---|---|---|---|---|---|
| 5 min | 3 | 5 | 60 s | 5.0 min | 0 | 0 | 0 | 2 | 13.0 s |
| 30 min | 3 | 25 | 72 s | 30.0 min | 0 | 0 | 0 | 2 | 11.3 s |
| 120 min | 1 | 97 (3 skipped) | 72 s | 116.6 min | 0 | 0 | 0 | 1 | 10.9 s |

The matching core-grid cells (`cut-5`, `cut-25`, `cut-100`, runs 1 to 10) also have 0 lost, 0 duplicated and 0 `silent_diff_intent`. The S9 runs have no dry worker, so the dry-worker columns are empty.

## Core grid runs 6 to 10

Full design, totals over 20 outage passes per fault (4 sizes × 5 runs). Runs 1 to 5 are in `../results-v2/`.

| Fault | Taps | Lost | Duplicated | `duplicated_by_intent` | `silent_diff_intent` | `silent_diff_vs_ref` | `ref_taps_differ` | Conflicts expected / shown | Skipped steps | Largest catch-up |
|---|---|---|---|---|---|---|---|---|---|---|
| cut | 2,202 | 0 | 0 | 0 | 0 | 12 | 12 | 23 / 23 | 48 | 27.4 s |
| lost replies | 2,207 | 0 | 0 | 0 | 0 | 8 | 14 | 17 / 17 | 43 | 24.9 s |
| flapping | 2,203 | 0 | 0 | 0 | 0 | 4 | 4 | 1 / 1 | 47 | 12.0 s |

## Differences from the plan

1. **Runs per scenario.** S1 to S8: 10, as planned. S9: 3 runs of 5 and 30 min, and 1 run of 120 min (the plan says 3).
2. **S2** takes the desk offline with the browser's offline switch (`setOffline`), not Toxiproxy, because the room board must stay online through the same proxy.
3. **S3 and S4** move the board's clock in the browser (Playwright's clock). The server's clock and day are real, so S4 checks the board's handling of yesterday's actions, not a server crossing midnight.
4. **S7.** The cloud's 901st ticket fails with a server error, so the USSD caller sees "Sorry, Twen has a problem right now", not a "full for today" message.
5. **S8** and the A4 runs use the dry worker, not the real SMS worker.
6. **The online-only board** is a separate build. The plan says it can be counted from the scenario scripts with no build. It does not simulate a nurse doing the action again after the outage.
7. **S9 tap spacing.** The plan doesn't fix the number of taps in a real-time outage. The S9 runs keep the core-grid tap counts and spread them out: one tap every 60 s (5 min) or 72 s (30 and 120 min), against about 4 taps a second in the core grid.
8. **A4** uses a 2.6 min outage instead of the core grid's 35 s, so that the 2-minute quiet rule can start.
9. **A1** only shows a failure when combined with A2 (above).
10. **X2** is new. The plan has no A2 scenario.

## Known limits

The earlier runs' limits still apply. Also:

1. `token-link.test.ts` (3 tests) fails on a clean `main` with "localStorage is not defined". It is not part of this change.
2. Oracle checks 1, 2 and 4: see above.
3. Measured cells: not in this set.
