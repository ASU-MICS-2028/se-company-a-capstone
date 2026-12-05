# Experiment plan: does the offline staff board keep the queue correct through outages?

**Status:** draft, for the team to agree by Mon 7 Dec. Issue [#13](https://github.com/ASU-MICS-2028/se-company-a-capstone/issues/13) (paper). It tests the design in the [offline board decision](https://github.com/ASU-MICS-2028/se-company-a-capstone/pull/77) and [contract v0.2.1](https://github.com/ASU-MICS-2028/se-company-a-capstone/pull/80).

## Why this experiment

The paper needs results from **real measurements, not simulated patients**. Public data on clinic waits doesn't exist for Ghana, and the two public hospital datasets we checked (Guangzhou outpatient, Rambam) don't record waits. Every number in this experiment comes from our own running system: the real board in a real browser, the real backend and the real database, with the network broken on purpose.

Staff at the health centre face power or internet cuts every week ([F11](../ux/research/findings.md)). The offline board is our answer, and the parallel availability figure in [availability-and-reliability.md](availability-and-reliability.md) (0.9989) depends on it working. This experiment checks that it does.

## Research questions

- **RQ1 (correctness):** Through a network outage, does the offline board apply every staff action **exactly once**, and does it **show staff every conflict** with what happened in the cloud?
- **RQ2 (which rules matter):** Which of the design's rules are necessary? If we remove each one in turn, what goes wrong?
- **RQ3 (cost):** How long does the board take to catch up after reconnecting, and how long are patients' "come now" texts held?

## Hypotheses and pass criteria (fixed before the full runs)

We commit this section before the full runs (Fri 11 Dec) and do not change it afterwards. Anything we change later is reported as a change.

| | Hypothesis | Pass when |
|---|---|---|
| H1 | No staff action is lost or applied twice | 0 lost and 0 duplicated across all runs |
| H2 | Every difference between the board and the cloud is shown to staff | 0 silent differences (defined under Measures) |
| H3 | Each rule in RQ2 is needed | Each ablation produces at least one failure that the full design does not |
| H4 | Catching up is quick | After a 100-action outage on measured MTN conditions, the outbox is empty within 60 s in 95% of runs |
| H5 | Texts are held only while needed | No "come now" text is sent while a hold is active, and every hold ends within 30 s of the outbox emptying |

With zero failures in *n* actions, the "rule of three" gives a 95% upper bound of about 3/*n* on the failure rate. That is how we report H1 and H2.

## What is being tested

The full design, as merged on `main` at the tag `experiment-v1`:

- the PWA board with its IndexedDB copy and outbox, idempotency keys, `occurredAt`, and "call this ticket" replay (#78, #83, #84);
- the backend rules: `ticket-conflict`, `day-closed`, `code-taken`, the 900 ceiling, the text hold on `pending` (#70, #80);
- the front-desk switch and the one-tab sender (Web Lock).

## Set-up

```
 Playwright (Chromium) ── drives the real board build (vite build + preview)
        │
        ▼
 Toxiproxy ── breaks the board's link: cut, lost replies, flapping, delay
        │
        ▼
 FastAPI backend ── PostgreSQL 16 (fresh database per run, from backend/compose.yaml)
        ▲
        │
 Cloud-side script (Python) ── USSD and web joins, patient cancels, a second board
```

- **Playwright** taps the real board as a nurse would: call, arrived, seen, no-show, recall, desk walk-ins. It can also reload the page, open a second tab and set the browser clock.
- **Toxiproxy** sits between the board and the API, so the browser sees genuine network failures, not a flag. It can drop a reply after the server has already acted, which is the failure idempotency keys exist for.
- **The cloud-side script** keeps the rest of the world moving during the outage, the way patients on USSD would.
- **Fresh database per run**, so runs can't affect each other. Several stacks run in parallel overnight.
- **Phone numbers** are generated at run time for the one-phone rule and live only in the run's database, which is deleted after the run. Results files hold counts only. SMS goes to the fake adapter, never the sandbox or a real handset.

## Factors

### Core grid: 16 cells × 25 runs = 400 runs

| Factor | Levels |
|---|---|
| Outage size (staff actions queued) | 5, 25, 100, 300. About 3 min, 15 min, 1 h and a whole morning of clinic work at 50 patients an hour |
| Fault | Clean cut. Lost replies (the server acts, the reply is dropped). Flapping (20 s on, 20 s off). Measured mobile conditions (delay and loss replayed from our own MTN and Telecel traces) |

Actions run at about one a second, so a "whole morning" run takes minutes, not hours. The real clock still matters for three rules (the two-minute hold, the one-minute clock leeway, midnight), so those have their own real-time runs below.

During every outage, the cloud-side script adds joins and, in a third of runs, a patient cancel by USSD on a ticket the board is about to act on.

### Special scenarios: 10 runs each

| # | Scenario | Expected |
|---|---|---|
| S1 | A patient cancels by USSD while the offline board marks them arrived | `ticket-conflict`, listed under "Couldn't apply after the outage" |
| S2 | Two boards: the front desk offline, a consulting room online, both act on one patient | One wins, the other's action is listed as a conflict |
| S3 | Board clock 30 s fast, 2 min fast, 5 min slow | 30 s accepted. 2 min fast refused (422) and listed. 5 min slow accepted, but refused if before the ticket was issued |
| S4 | Outage across midnight | Yesterday's actions listed once as "from yesterday", not sent, local copy cleared |
| S5 | Page reloaded during the outage | The board opens offline, and the outbox and copy survive |
| S6 | Two tabs open on the front-desk laptop | Only one tab sends, and nothing is sent twice |
| S7 | Offline walk-ins `B-901` onwards, cloud close to its 900 ceiling | No code clash. Cloud stops at 900 |
| S8 | Front-desk laptop closed with actions still queued | Texts held from two minutes after it goes quiet, released on the first `pending=0` |
| S9 | Real-time outages of 5, 30 and 120 min (3 runs each) | Same results as the matching core-grid cells |

### Ablations (RQ2): 10 runs each, on the 25- and 100-action cells

Each switches off one rule through a test-only build setting (`VITE_ABLATE_*`). Production builds never read these settings.

| Ablation | Rule removed | Failure we expect to see |
|---|---|---|
| A1 | Idempotency key on replay | Lost replies turn into duplicated actions |
| A2 | "Call this ticket" (replays "call next" instead) | The cloud calls a different patient than the nurse did |
| A3 | `occurredAt` (the server stamps its own time) | Consultation times are wrong, which corrupts `meanServiceMinutes` and every predicted wait |
| A4 | The text hold | "Come now" texts sent from stale information during the outage |

A3 links this study to the wait-time predictor: without the right timestamps, the predictor's inputs are wrong.

### Comparison: an online-only board

With no offline mode, every action during an outage is refused and has to be redone by hand afterwards. We count this directly from the scenario scripts (every action inside the outage window), so no separate build is needed. It is the "before" number in the paper.

## Measures

The **oracle** is a log the harness writes of every action it intended, with its ticket and time. After each run, once the outbox is empty, it is compared with the database.

| Measure | How |
|---|---|
| Lost actions | An intended action with no event and no listed conflict |
| Duplicated actions | Two events from one intended action, or one ticket code issued twice in a day |
| **Silent differences** (the key measure) | The final state of a ticket differs from a reference run of the same script with no outage, and the board did not list it as a conflict |
| Conflicts shown | The count listed under "Couldn't apply after the outage", compared with the count the oracle expects |
| Timestamp error | \|`calledAt` or `closedAt` − the real tap time\| |
| Catch-up time | Reconnect to outbox empty, in seconds |
| Text holds | Count and length of holds, and "come now" texts sent during a hold (should be 0) |
| Data on the device | Full phone numbers found in IndexedDB (should be 0). Yesterday's copy present after a new day starts (should be none) |

**Joseph writes the oracle checks** from the contract, not Kobina, who built the board. Having someone else write the check is what makes the result believable. They are in [oracle-checks.sql](oracle-checks.sql): lost and duplicated taps, the conflicts to list, timestamp error, text holds, and the final state for the silent-difference diff. The harness logs every tap the board makes (`key,action,ticket_id,occurred_at`), and the checks compare that log with the run's database.

## Real network conditions

Joseph and Micheal each run a probe on a phone hotspot, one on MTN and one on Telecel, for one working day (8:00–16:00) at least. Every 10 s it sends an HTTPS request to the deployed API and records the round-trip time, or a failure. These traces drive the "measured mobile conditions" fault in Toxiproxy, and they appear in the paper as a short description of the network a clinic actually gets.

## Who does what

The demo (Thu 10 Dec) comes first. These tasks are stretch items in [Sprint 4](../scrum/sprint-4-backlog.md) and are finished on Fri 11.

| Who | Task | Needed by |
|---|---|---|
| Kobina | The real HTTP client for the board (#18, a Sprint 4 Must). Playwright harness. Toxiproxy wiring. Ablation settings | #18 Tue 8; harness Fri 11 |
| Eric | Backend in compose with a fresh database per run. Export of events per run | Fri 11 |
| Joseph | Backend offline rules (#76, a Sprint 4 Must). Oracle checks as SQL. MTN network probe. Runs the experiment and tags `experiment-v1` | #76 Wed 9; probe Mon 7; runs Fri 11–Sat 12 |
| Henry | Analysis notebook: tables, rule-of-three bounds, catch-up and hold figures | Sun 13 |
| Micheal | Telecel network probe. Method and results sections. Related work on offline-first and local-first software | Probe Mon 7; draft Mon 14 |

## Timeline

| Date | Step |
|---|---|
| Sat 5 – Sun 6 Dec | Merge #62 → #70 → #77 → #80 → #78, then #83 and #84. Plan agreed |
| Mon 7 | Network probes run for a working day |
| Mon 7 – Wed 9 | Demo work: #18 and #76 (both needed by the experiment too) |
| Thu 10 | Demo (Milestone 2) |
| Fri 11 | Harness and oracle finished. Pilot: 3 runs per cell. Commit the hypotheses section. Tag `experiment-v1`. Full runs start overnight |
| Sat 12 | Special scenarios, real-time runs, ablations |
| Sun 13 | Analysis. Results tables to Micheal |
| Mon 14 | Full paper draft |
| Wed 16 | Final paper |
| Fri 18 | ASERC |

## Threats to validity (for the paper)

- **A lab, not a clinic.** Faults come from a proxy, and nurses are a script. The measured MTN and Telecel traces make the network side realistic. Staff behaviour is not.
- **One browser.** Chromium only. The health centre's computer is a desktop, and we don't know its browser.
- **Compressed time.** The core grid runs actions about once a second. The real-time runs (S9) check that this doesn't change the results.
- **We built what we test.** The oracle is written independently from the contract, the hypotheses are fixed before the runs, and the harness and raw counts are in the repository so others can rerun them.

## What it does not cover

- Power cuts that kill the laptop itself. A dead board can't take actions, so there is nothing to lose. The paper notes this as a common-cause failure, as the availability document already does.
- The wait-time predictor's accuracy. That stays as a separate, smaller part of the paper, on simulated days, and says so.
