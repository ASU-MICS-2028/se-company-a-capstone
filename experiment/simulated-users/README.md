# Simulated users and load (#30)

**Simulated users (scripted personas), not real participants.** 100 scripted personas each did a whole visit to Twɛn at the same time, on a local copy of the app. This measures what a script can: whether each task can be finished, in how many steps and how long, which errors appear, layout problems at each phone width, and how the API holds up under load. **It is not a user test and gives no SUS score.** A script follows the path we wrote for it, so it cannot tell us what a real patient or nurse finds confusing. User tests with SUS have still not been run.

Run on 17 Dec 2026 on an Apple M3 laptop (8 cores, 24 GB, macOS 27.2): PostgreSQL 16 in Docker, one uvicorn process (as on the demo VM), the production build served by `vite preview`, and Chromium from Playwright 1.63. **Not the demo VM**, which has one vCPU and would be slower. No SMS worker ran and no gateway app ID was set, so nobody could be texted. Phone numbers were made up at run time and never saved.

## Who the 100 personas are

Made by [personas.mjs](personas.mjs) (seeded, so the same file every time) from [the personas](../../docs/ux/personas.md) and [the research findings](../../docs/ux/research/findings.md). The full list is [personas.json](personas.json).

| Personas | How many | What they do differently |
|---|---|---|
| Button phone on USSD (Adwoa) | 40 | 10 press a wrong key first, 15 check their ticket, 5 cancel, 17 come to the desk |
| Smartphone on the web (Kwame) | 30 | Phones 360 to 412 px wide; the number typed four ways; 3 type a short number first, 6 skip the consent box first, 10 on a weak network (400 ms, 400 kbit/s), 6 use the keyboard only; 19 come to the desk |
| Low vision, 200% zoom (Maame Akosua) | 8 | A 360 px phone at 200% zoom, which lays the page out at 180 CSS px (ACC08) |
| Small Android phone | 5 | 280 or 320 px wide, weak network |
| No phone | 13 | The front desk issues them a paper code (F13) |
| Staff | 4 | Records at the front desk (check-ins and walk-ins), a nurse calling patients, a nurse in a second room whose laptop loses the network for about 30 s, and an administrator reloading the board |

Times are scaled down so the whole morning takes about three minutes: travel is seconds, not minutes, and a consultation is 2 to 5 s. Patient task times include the pauses the script makes for reading and typing, so they show the path, not how fast the server is. The request tables show server speed.

## What happened

All numbers are from [results/summary.md](results/summary.md), built from the raw CSVs in [results/](results/).

On main (`results/run/`), every persona except the 8 low-vision ones finished every task:

| Task | Completed | Median steps | Notes |
|---|---|---|---|
| Join by USSD | 40 of 40 | 3 (4 after a wrong key) | All 10 wrong keys got "Please reply 1 or 2." |
| Check, then cancel by USSD | 15 of 15 checks, 5 of 5 cancels | 2 and 3 | |
| Join on the web | 35 of 35 (30 smartphone, 5 small Android); **0 of 8 at 200% zoom** | 4 | The 3 short numbers and 9 skipped consent boxes were all marked as errors on the page |
| Keyboard only: reach the phone box | 6 of 6 | 2 Tab presses | |
| See place in line on the ticket page | 35 of 35 | | |
| Paper code at the desk | 13 of 13 | 2 | |
| Checked in at the desk | 40 of 40 | | |
| Ticket page shows the check-in | 23 of 23 | | Median 18.3 s after the tap, slowest 24.2 s: the page refreshes every 30 s |
| Nurse: call the next patient, mark done | 54 of 55 calls, 53 of 53 done | 1 each | The failed call is a fault in our script (below) |
| See that the board is offline | 1 of 1 | | The notice came 14.6 s after the network went (9.9 to 14.6 s over the runs I kept) |
| Send offline taps after reconnecting | 1 of 1 | 8 taps | "Back online. 9 changes sent."; nothing listed under "Couldn't apply" |

No patient was called twice: in the database no ticket has two `called` events.

The 13 low-vision and small-phone personas were run again on the build of PR #166 ("Every screen fits narrow Android phones", not yet merged at the time). All 13 joined, were checked in, and saw the check-in on their ticket page (`results/rerun-on-pr166/`).

### Server speed during the run (unthrottled requests)

| Request | Requests | p50 | p95 | Max |
|---|---|---|---|---|
| Web join (`POST /clinics/:c/web-tickets`) | 35 | 62 ms | 203 ms | 398 ms |
| Ticket page (`GET /web-tickets/:id`) | 58 | 45 ms | 119 ms | 121 ms |
| Board's queue (`GET /clinics/:c/queue`) | 227 | 81 ms | 181 ms | 340 ms |
| Check in (`POST /tickets/:id/arrived`) | 40 | 82 ms | 203 ms | 242 ms |
| Call next (`POST /clinics/:c/queue/call-next`) | 54 | 19 ms | 114 ms | 147 ms |
| USSD step that joins | 45 | 46 ms | 260 ms | 349 ms |

Every request answered 2xx except those the offline nurse's laptop could not send while cut off (18 calls, then replayed), and one `call-next` with no answer at the moment the laptop came back.

### Load: everyone at once, no browsers

[ramp.mjs](ramp.mjs) sent N web joins at once, then N ticket reads, then N whole USSD dials (three steps each), from an empty queue each time, with the rate limits raised.

| At once | Web joins: p50 / slowest | Ticket reads: p50 / slowest | USSD steps: p50 / slowest | Errors |
|---|---|---|---|---|
| 10 | 0.4 s / 0.9 s | 0.4 s / 0.4 s | 0.02 s / 0.9 s | 0 |
| 50 | 2.3 s / 4.5 s | 1.2 s / 2.2 s | 0.09 s / 4.4 s | 0 |
| 100 | 4.6 s / 9.1 s | 2.5 s / 4.3 s | 0.14 s / 7.3 s | 0 |
| 200 | 9.0 s / 18.0 s | 4.5 s / 8.7 s | 0.28 s / 16.9 s | 0 |
| 300 | 13.6 s / 27.0 s | 6.4 s / 12.8 s | 0.31 s / 26.5 s | 0 |

Nothing failed, even at 300 at once, but the time grows in a straight line: this laptop handled about 11 joins a second and 23 ticket reads a second. Joins run one at a time by design, because every write locks the clinic first ([decision](../../decisions/2026-12-01-every-write-locks-the-clinic-first.md)). We did not find out where the read time goes. The USSD menu screens stay fast; the step that joins waits behind the other joins.

With the default limits, the 61st web join from one address in an hour and the 121st ticket read from one address in a minute got `429` ([results/limits.csv](results/limits.csv)). The limits are kept in the API's memory, so restarting it clears them.

## Issues found

1. **On main, nobody at 200% zoom could join on the web (0 of 8).** At 180 CSS px the hint under the phone box does not wrap, so the page is 296 px wide and scrolls sideways (also at 280 px), and the consent text lies over "Get my ticket", so a tap on the button lands on the consent label. **PR #166 fixes both**: on its build all 8 joined and nothing scrolled sideways.
2. **The ticket page is still hard to read at 200% zoom on PR #166's build.** The code breaks across two lines ("B-" then "014"), the "Leave home around" time, the expected times and the masked number are cut off at the card's edge, and the progress labels run together ("BookedLeave home"). In 4 of 8 runs the page also scrolled 5 px sideways. Screenshot: [results/ticket-page-180px-on-pr166.png](results/ticket-page-180px-on-pr166.png). This matters for Maame Akosua (ACC08).
3. **The board tells the nurse it is offline 10 to 15 s late** (9.9 to 14.6 s over the runs I kept). The taps in that time were still kept and sent, so nothing was lost, but the nurse does not know the board is offline straight away.
4. **The ticket page shows a check-in up to 30 s late** (median 18 s), because it refreshes every 30 s.
5. **Two nurses on a shared board can't tell whose patient is whose from the queue.** Both sign in as `nurse`, the rows do not say which room called a patient, and the log says "By Nurse" for both. The status line ("B-003 called to the desk.") is the only sign. Our first script took "the newest Mark done button" and sometimes marked the other room's patient done; a tired nurse could do the same. Worth checking with a real nurse.
6. **A web patient can't cancel.** Cancelling is on the USSD menu (FR02) and on the board, not on the web ticket page. A web patient who can't come keeps their place until staff remove it.
7. **The per-address limit could refuse real patients.** 60 web joins an hour from one address is fine for most mornings, but a clinic's Wi-Fi or a mobile network can put many patients behind one address, and the nurse persona sees 50 to 150 patients before noon (B1).
8. **Under a sudden crowd, joins wait.** 300 web joins at once all succeeded, but the slowest took 27 s on this laptop and would take longer on the one-vCPU VM. We did not test what a phone does if it gives up waiting and tries again.

Faults in our own script, which we fixed and reran (the numbers above are from the fixed runs):

- The "wait until the board is ready" check looked for "Call next patient", which the records role does not have, so the front desk stopped after its first check-in.
- Two `p[role=status]` elements on the board made the status-line read fail quietly; it now reads the board's feedback line.
- The one failed call above: right after the offline nurse came back, the status line still said "B-037 called to the desk." from the replay, and the script took it as a new call. The database shows B-037 called once and seen once.
- Repeated runs reuse each persona's made-up number, so after five runs the per-phone limit (5 joins an hour) refused them; restart the stack between runs.

## What this does not show

- What real people understand. The scripts never misread a screen, lose their glasses, or give up. SUS needs real people answering ten questions, so there is no SUS score here.
- Real phones and networks. The weak network is Chromium's throttle and "200% zoom" is a narrow layout, not a real Android with its text size turned up. USSD went straight to the API, not through the class gateway or an MTN phone.
- The demo VM. All speeds are from one laptop.
- Accessibility beyond what was checked: sideways scrolling, targets under 24 px (none found), keyboard reach of the phone box, and errors marked with `aria-invalid`. No screen reader was used.

## Reproduce

From the repo root, with Docker running, after `npm ci` in `frontend/` and in `frontend/e2e/` (about 10 minutes in all):

```bash
experiment/simulated-users/stack.sh start                       # default limits
node experiment/simulated-users/ramp.mjs limits                 # -> results/limits.csv
experiment/simulated-users/stack.sh start TWEN_WEB_JOINS_PER_ADDRESS_PER_HOUR=100000 TWEN_WEB_JOINS_PER_ADDRESS_PER_MINUTE=100000 TWEN_WEB_READS_PER_ADDRESS_PER_MINUTE=100000
node experiment/simulated-users/run.mjs                         # about 3 min -> results/run/*.csv
node experiment/simulated-users/ramp.mjs ramp                   # about 2 min -> results/ramp.csv
python3 experiment/simulated-users/summarise.py                 # -> results/summary.md
experiment/simulated-users/stack.sh stop                        # stops it all and deletes the database
```

`SIM_SAMPLE=3` runs three patients of each kind as a quick check. To run the narrow personas on another build, serve it with `vite preview --port 4174` and run `SIM_WEB=http://localhost:4174 SIM_IDS=P071,...,P083 SIM_OUT=rerun-on-pr166 node experiment/simulated-users/run.mjs`. `stack.sh` writes throwaway passwords and a throwaway USSD secret to `$TMPDIR/twen-sim/secrets`, outside the repo.

| File | What it holds |
|---|---|
| `personas.mjs`, `personas.json` | The persona generator and its 100 personas |
| `stack.sh` | Starts and stops the local copy |
| `run.mjs` | The journeys; writes `tasks.csv` (one row per task), `requests.csv` (every API request) and `layout.csv` (one row per page checked) |
| `ramp.mjs` | The ramp and the rate-limit check |
| `summarise.py` | Builds `results/summary.md` |
