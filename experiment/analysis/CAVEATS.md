# Threats and caveats

Edited by hand. `analyse.py` copies this list into RESULTS.md. Each point says where it comes from.

### How the runs were made

- 5 runs per cell, not the plan's 25 (results/README.md, deviation 1). Ablations ran on `cut-25` and `lost-replies-25` only, 5 runs each, not 10 runs on the 25- and 100-action cells (deviation 2).
- Taps came every 250 ms plus the time a tap takes (`TWEN_GAP_MS=250`), not one a second (deviation 3). A "300-action" outage lasted 103 to 137 s with cut, lost replies or flapping (`outage_s` in out/runs.csv), not a morning. The rules that use the real clock (two-minute hold, one-minute clock leeway, midnight) were not tested in real time: S3, S4, S8 and S9 did not run in either round (deviation 7).
- One laptop, one Chromium, API and database on the same machine. The only network faults are the ones Toxiproxy adds (limit 7).
- The script made no walk-ins (limit 9), so desk tickets and the 900 ceiling were not exercised. No second board (S2) and no web joins, only USSD joins and cancels (deviation 6).
- The tags `experiment-v1` and `experiment-v2` are on experiment branches, not on `main` (deviation 8; results-v2/README.md).

### What the measures can and cannot show

- Bounds are per tap (or per touched ticket). Taps in one run share a database, a seed and a fault, so they are not independent, and the per-tap bound is optimistic. The per-run bound (0 failing runs out of all full-design runs) is in RESULTS.md next to it.
- `silent_diff_vs_ref` in results/ (1,733 in total) mostly counts the script, not the board: it picked whom to tap by place on screen, so the reference pass tapped different people (results/README.md, limit 1). Use results-v2 for this measure. The 24 left in results-v2 are all in the 5 runs with patient cancels, where "call next" picks a different person in the two passes (results-v2/README.md).
- `silent_diff_intent` replays the script's own taps through the state table, so it checks the board against what the nurse did, not against a run with no outage.
- Oracle check 4 (`ts_max_abs_s` in summary.csv) is inflated for recalled tickets. It compares every `call` tap with the ticket's final `called_at`, so a ticket that was called, recalled and called again reports the time between the two calls as error. Examples: results `measured-300/04` 56.1 s and `cut-100/02` 18.5 s are both a call, recall, call sequence (taps.csv). `server_err_s` in out/ uses only the last tap per ticket and action, so it does not have this problem.
- A1 cannot be read from oracle checks 1 and 2: with no keys, every tap shows as both lost and duplicated (30 and 30 a run). Use `duplicated_by_intent` (results/README.md, limit 2).
- A1 had almost nothing to break. In all 80 lost-replies passes (both rounds, full design and ablations), exactly one board action reached the server before the outage ended, and in all 80 cut passes none did (board events in events.csv with `at` before metrics.json `outageEnd`, minus the warm-up taps). After the first dropped reply the board treats the link as down and queues the rest. That is the first tap of the outage, and it was always `arrived`, `call`, `seen` or `no_show`. The server answers a repeat of these moves with 200 and no new event (`is_repeat` in backend/app/queue.py), so a replay with no key could not duplicate them. Only `recall` and desk walk-ins are not repeat-safe, and neither was the dropped one. So "A1 showed no duplicates" does not show the key is unneeded.
- A2's only measured effect is on time: "call next" sends no `occurredAt`, so the server stamps its own time (results/README.md, limit 3). With fixed tickets and no cancels in most A2 runs, the server's "next" was the same person the nurse called, so the wrong-patient failure the plan expected did not appear.
- A4 ran on cells where holds never happen, even with the full design (results/README.md, limit 4). It tells us nothing about the hold.
- No SMS worker and no provider key in either round, so "come now texts sent during a hold" (H5) cannot be counted (limit 5). Holds are read from `texts_held` and `texts_resumed` events.
- Holds still open when a run was exported (`hold_open_at_end`) started within about 0.2 s of the outbox emptying, and the export ran straight after. They are cut off by the export, not shown to last.
- The "quiet" holds in the 300-action cells were recorded at the moment the outbox emptied, not two minutes into the outage (`held_minus_outbox_empty_s` in out/holds.csv). With no SMS worker, nothing checks for a quiet board during the outage, so the hold appears only when the board's next request arrives.
- `catch_up_s` in the 5-action cells (about 11.5 s) is longer than in the 25-action cells (about 5 s). It looks like the time the board takes to notice the link is back, not the time to send its outbox. Worth a check with the person who built the board before reading it as a cost of outage size.
- In the flapping 100 and 300 cells `catch_up_s` is about 0: the board sends during each 20 s "on" window, so little is left when the outage ends.
- results-v2 `catch_up_s` can include up to two 10 s request timeouts (results-v2/README.md). `lost-replies-300/03` in results-v2 has a 23.1 s tap-time error from a held button, not from the board's record (results-v2/README.md, failed tests).

### The measured cells and H4

- Round 1's measured cells replayed short night-time MTN samples with no failed slot, so "measured" meant delay only, never a cut (results/README.md, "Measured fault"). Their catch-up of about 0 s does not test H4. Round 2 has no measured cells. H4 waits for the third round.

### The network probe

- MTN only. No Telecel trace yet (deviation 4).
- Snapshot taken on 15 Dec at about 00:29 GMT. At that point the working-day hours covered were Mon 14 Dec 14:18 to 16:00 only (1.7 h). The working-day figures rest on that one afternoon, and one 31-minute failure burst (14 Dec, 15:29 to 16:00) drives them. Rerun with the full file after Tue 15 Dec 16:00.
- RTT by hour mixes days. Saturday 12 Dec gives most of the daytime hours, and that was a weekend.
- A failed check is a request with no answer from the laptop. `gaierror` means the name lookup failed, so a drop in the laptop's Wi-Fi to the phone hotspot looks the same as an MTN drop.
- A failing check waits up to 10 s for its timeout, so gaps between checks open up during failures. Burst length is measured from the first failed check to the next good one.
- Accra is on GMT all year, so the probe's UTC times are local clinic time.
