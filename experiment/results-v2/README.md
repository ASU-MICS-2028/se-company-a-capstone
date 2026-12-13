# Offline board experiment: second runs (#13)

The second set of runs, on 13 Dec 2026, on code with two changes the first runs ([`../results/`](../results/README.md), PR #125) pointed to:

- **#126**: every board request gives up after 10 s and counts as "no connection" (issue #124).
- **#127**: the script plans every tap (which ticket, which action) from the seeded queue before the run, so the outage run and its reference run tap the same tickets.

Data only. The analysis and the paper are the team's to write. Same files, columns and set-up as the first runs (see that README). This one only lists what is different.

- Code: tag `experiment-v2` = commit `a1c4532`, on branch `13-fixed-tickets` (PR #127, which builds on #126). It is not on `main` until those merge. `summary.csv` was made with the later `b1be0e0`, which only changes how `ref_taps_differ` is counted (below).
- Plan, H1–H5 and the rule of three: [docs/quality/offline-board-experiment.md](../../docs/quality/offline-board-experiment.md).

## What ran

13 Dec, 03:28 to 05:18 GMT. Same machine, tap gap (`TWEN_GAP_MS=250`), seeds and cloud script as the first runs. No SMS worker and no provider key: nothing was texted.

| Set | Cells | Runs per cell | Tests passed | Staff taps (outage passes) |
|---|---|---|---|---|
| Core grid | 12: sizes 5, 25, 100, 300 × cut, lost replies, flapping | 5 | 58 / 60 | 6,553 |
| Ablations A1–A4 | `cut-25`, `lost-replies-25` | 5 | 40 / 40 | 1,200 |

Every cell passed 5 of 5 except `lost-replies-100` and `lost-replies-300` (4 of 5 each). **The measured cells were not run.** They wait for a working-day MTN probe (Mon 14 Dec, 8:00–16:00 GMT), and the first runs' night-time traces are not reused.

**The 2 failed tests** both failed the harness's 1 s tap-time check. Both passes finished and were exported, so their files and `summary.csv` rows are here.

| Test | Pass | Tap | Off by | What the files show |
|---|---|---|---|---|
| `lost-replies-100` run 5 | reference (no fault) | 86 | 1.6 s | One slow tap, like the 2 failures in the first runs |
| `lost-replies-300` run 3 | outage | 100 (check in B-071) | 23.1 s | The next tap also started 23 s late, so the board held its buttons for about 23 s. That is about two 10 s timeouts (a send, then its one retry) on a request that got no answer. The harness reads its clock before Playwright waits for the button, so the wait shows as a gap in tap time |

## Compared with the first runs (#125)

Full design, outage passes. First runs: the same 12 cells (measured left out). Counts are totals over 20 runs per fault.

| Fault | Taps (first / second) | Lost | Duplicated | `silent_diff_intent` | `silent_diff_vs_ref` (first → second) | `ref_taps_differ` (first → second) | Conflicts expected / shown (second) | Skipped steps (second) |
|---|---|---|---|---|---|---|---|---|
| cut | 2,202 / 2,188 | 0 / 0 | 0 / 0 | 0 / 0 | 384 → 10 | 1,751 → 14 | 17 / 17 | 62 |
| lost replies | 2,250 / 2,169 | 0 / 0 | 0 / 0 | 0 / 0 | 485 → 13 | 1,752 → 15 | 21 / 21 | 81 |
| flapping | 2,250 / 2,196 | 0 / 0 | 0 / 0 | 0 / 0 | 412 → 1 | 1,309 → 2 | 2 / 2 | 54 |

`ref_taps_differ` for the first runs is as that README's table had it (counted tap by tap). For the second runs it is counted as a multiset, so a skipped step doesn't shift every later pair.

Ablations (A1–A4, `cut-25` and `lost-replies-25`): `silent_diff_vs_ref` and `ref_taps_differ` are 0 in all 40 runs (first runs: 30–38 per ablation and cell). The other columns match the first runs: A1 shows 30 "lost" and 30 "duplicated" per run in oracle checks 1–2 (no keys to match on) and `duplicated_by_intent` 0. A2 and A3 have a largest tap-time error of 12.4–13.2 s. A4 has no holds.

### The 24 remaining `silent_diff_vs_ref`

They are in 5 runs: `cut-300` runs 1 and 4, `lost-replies-300` runs 1 and 4, and `flapping-100` run 2. All 5 are runs where the cloud script cancelled 3 tickets by USSD during the outage (`seed % 3 == 0`). In the 3 runs checked by hand (`cut-300/01`, `lost-replies-300/04`, `flapping-100/02`), the pattern is the same:

1. In the outage pass the board is offline and does not know about the cancels, so the nurse checks in and calls the cancelled patients. Those taps are refused when the board reconnects and are listed as conflicts (`conflicts_expected_409` = `conflicts_shown`).
2. In the reference pass the board sees the cancels, so those steps are skipped. "Call next" then calls the next people in the line instead.
3. From then on the two passes have different people at the desk. Planned "done" and "missed" steps for people who are not at the desk in one pass are skipped there. The differing tickets are these people: still "called" or "arrived" in one pass, "seen", "no-show" or "called" in the other.

`silent_diff_intent` (the board's final state against the taps the script made) is 0 in all 5 runs.

## Skipped steps

A planned step is skipped, not swapped for another ticket, when its ticket has no matching button on screen. This happens when a patient cancelled, or when the board called someone other than the person the plan expected (the plan's guess at the line order is simple: by ticket code, with recalls at the back). Both passes of a run skip the same steps unless the cloud changed the queue. `intended` counts only the taps made. In the second runs, 197 steps were skipped across the 60 core outage passes. The ablation runs skipped none.

## Changes from the first runs' set-up

- New local stack: the first one was deleted after #125. Same versions (PostgreSQL 17.12, Python 3.13.18, Toxiproxy 2.12.0, Playwright 1.63.0, Node 26.13.1), a new experiment-only database, a new staff token and gateway secret (outside the repo).
- `catch_up_s` can now include up to two 10 s timeouts per tap, where the first runs had a request waiting with no limit. Largest values: cut 25.3 s (first runs 18.1 s), lost replies 33.1 s (17.0 s), flapping 11.7 s (11.7 s).

## Known limits

The first runs' limits 2–9 still apply, apart from limit 1, which this set of runs addresses. Also:

1. The remaining `silent_diff_vs_ref` (above) comes from runs with patient cancels. The plan's "call next" leaves the choice to the board, so after an offline call of a cancelled patient the two passes call different people.
2. Measured cells: not in this set (see above).
