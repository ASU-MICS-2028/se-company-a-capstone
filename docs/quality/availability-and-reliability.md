# Availability and reliability (#12)

**Owner:** Joseph Etse. **Status:** first full calculation, 3 Dec 2026. Every number below comes from [`availability.py`](availability.py) (`python3 docs/quality/availability.py`), which checks its own formulas with asserts before it prints. Change an input there, re-run it, and paste the new tables here.

**What "available" means.** Patients can join and get their "come now" text. Staff can issue desk tickets and call the next patient. This follows the lecturer's order: availability first, then performance, then reliability ([order for assessing quality attributes](../../knowledge/order-for-assessing-quality-attributes.md), [performance versus reliability](../../knowledge/performance-versus-reliability.md)).

## Formulas

- **Availability of one part:** A = MTBF / (MTBF + MTTR). MTBF is the mean time between failures, and MTTR is the mean time to repair. Both are in hours.
- **Series** (every part is needed): A = A₁ × A₂ × … The chain is never better than its weakest part.
- **Parallel** (either path will do): A = 1 − (1 − A₁)(1 − A₂). This assumes the two paths fail independently. We test that assumption below, because here they don't.
- **Reliability**, the chance of running for a time t with no failure: R(t) = e^(−t/MTBF). For a chain, failure rates add, so MTBF_chain = 1 / Σ(1/MTBFᵢ). We use t = 8 h (a clinic day) and t = 730 h (a month).
- A month is 730 h. "Down per month" = (1 − A) × 730 h.

## Components and how they connect

The containers are the ones in the [C4 diagrams](../architecture/c4.md): patient web page, staff board, API, outbox worker and PostgreSQL. All of them run on one host with Docker Compose ([hosting decision](../../decisions/2026-11-24-dev-tunnel-and-an-always-on-free-demo-host.md)). The [outbox worker decision](../../decisions/2026-11-24-outbox-worker-is-a-separate-polling-process.md) puts the worker on the text path only, so a failed worker or SMS gateway delays texts but never stops the queue.

| Path | Parts in series |
|---|---|
| USSD join | patient's mobile network → Africa's Talking USSD → host → API → PostgreSQL |
| Web join | patient's mobile network (data) → host → web app → API → PostgreSQL |
| "Come now" SMS | host → PostgreSQL → outbox worker → Africa's Talking SMS → patient's mobile network |
| Join + text | the join path and the SMS path together (shared parts counted once) |
| Staff board, cloud | staff laptop → clinic power and internet → host → web app → API → PostgreSQL |
| Staff board, offline | staff laptop → local power (laptop battery + UPS). The board keeps working from its local copy and replays when the connection is back ([PR #77](https://github.com/ASU-MICS-2028/se-company-a-capstone/pull/77), [PR #78](https://github.com/ASU-MICS-2028/se-company-a-capstone/pull/78)) |

The staff board is the two board paths **in parallel**: the paper's key figure.

## Component figures

S = sourced, A = assumed, M = measured by us. An assumption is a number we picked and must defend; each says what would replace it.

| Component | MTBF (h) | MTTR (h) | A | Down / month | Basis |
|---|---:|---:|---:|---:|---|
| Web app (built static files, served by Caddy) | 2,190 | 0.50 | 0.99977 | 10 min | **A:** a bad build about once a quarter, rolled back in 30 min. |
| API (FastAPI process) | 720 | 0.10 | 0.99986 | 6 min | **A:** one crash or hang a month. **M:** a killed API answers `/health` again in 0.42 s (below). The 6 min allows for noticing a hang. |
| PostgreSQL 16 | 4,380 | 0.50 | 0.99989 | 5 min | **A:** twice a year (full disk, memory, upgrade). **M:** a restart is healthy in 0.44 s (below). |
| Outbox worker | 720 | 0.10 | 0.99986 | 6 min | **A:** same process type and restart policy as the API. |
| Africa's Talking SMS | 1,605 | 0.65 | 0.99960 | 18 min | **S:** monthly uptime on the [Africa's Talking status page](https://status.africastalking.com/uptime), Jan–Nov 2026, read 3 Dec 2026. Five months had downtime: Feb 99.843 %, Apr 99.952 %, Jun 99.792 %, Aug 99.986 %, Sep 99.983 %. |
| Africa's Talking USSD | 2,004 | 3.60 | 0.99821 | 1.3 h | **S:** same page. Four months had downtime: Feb 98.587 %, Apr 99.976 %, Jun 99.501 %, Sep 99.967 %. |
| Patient's mobile network | 720 | 3.60 | 0.99502 | 3.6 h | **A:** 99.5 %. The NCA tightened mobile quality-of-service rules in Feb 2026 ([NCA](https://nca.org.gh/2026/02/15/nca-amends-quality-of-service-qos-key-performance-indicators-for-mobile-telecommunications-services/)), but we found no published availability figure per network. |
| Clinic power and internet | 168 | 4.00 | 0.97674 | 17.0 h | **S (MTBF):** F11, staff report outages about once a week (B7: weekly 2, monthly 1) ([findings](../ux/research/findings.md)). **A (MTTR):** 4 h. The survey did not ask how long outages last. |
| Demo host (Oracle Always Free VM) | 720 | 7.30 | 0.98996 | 7.3 h | **A:** 99 %. The Free Tier has no SLA ([Oracle Free Tier FAQ](https://www.oracle.com/cloud/free/faq/)), and an idle instance can be reclaimed ([hosting decision](../../decisions/2026-11-24-dev-tunnel-and-an-always-on-free-demo-host.md)). |
| Pilot host (paid VM, e.g. DigitalOcean) | 8,760 | 0.88 | 0.99990 | 4 min | **S:** 99.99 % monthly uptime per Droplet in the [DigitalOcean Droplet SLA](https://docs.digitalocean.com/products/droplets/details/sla), read 3 Dec 2026. This is the host costed in the [budget](budget.md). |
| Staff laptop | 4,380 | 2.00 | 0.99954 | 20 min | **A:** a freeze or failed update twice a year, fixed in 2 h. |
| Local power (laptop battery + UPS) | 168 | 3.43 | 0.97999 | 14.6 h | **A:** 98 %, kept from the proposal (§6). It is down only when a cut lasts longer than the battery and the UPS. |

**How the status page becomes MTBF and MTTR.** A month at 99.843 % lost 0.157 % of 730 h, so 1.15 h. We count each month with downtime as one failure. That keeps A exact, but MTBF is an upper bound and MTTR a lower bound, because one bad month could hold two incidents. The status page measures Africa's Talking's own platform. It showed 100 % for November, although it lists an MTN USSD disruption on 20–22 Nov, so problems on a telco's side are likely missing. The mobile-network row is there to cover them.

## Results

### On the demo host (Oracle Always Free), for the 18 Dec talk

| Path | A | Down / month | System MTBF (h) | R(8 h day) | R(month) |
|---|---:|---:|---:|---:|---:|
| USSD join | 0.9830 | 12.4 h | 204 | 0.9616 | 0.0281 |
| Web join | 0.9846 | 11.3 h | 206 | 0.9619 | 0.0290 |
| "Come now" SMS | 0.9844 | 11.4 h | 199 | 0.9607 | 0.0257 |
| USSD join + text | 0.9825 | 12.8 h | 145 | 0.9463 | 0.0065 |
| Web join + text | 0.9840 | 11.7 h | 146 | 0.9466 | 0.0067 |

| Staff board | A | Down / month |
|---|---:|---:|
| Cloud only | 0.9660 | 24.8 h |
| With offline PWA, naive parallel (independent paths) | 0.9993 | 30 min |
| **With offline PWA, laptop shared by both paths** | **0.9989** | **49 min** |
| With offline PWA, worst case (outages fully correlated) | 0.9795 | 14.9 h |

### On a paid pilot host (the budgeted design)

| Path | A | Down / month | System MTBF (h) | R(8 h day) | R(month) |
|---|---:|---:|---:|---:|---:|
| USSD join | 0.9929 | 5.2 h | 276 | 0.9715 | 0.0712 |
| Web join | 0.9944 | 4.1 h | 280 | 0.9718 | 0.0735 |
| "Come now" SMS | 0.9943 | 4.2 h | 267 | 0.9705 | 0.0651 |
| USSD join + text | 0.9924 | 5.6 h | 178 | 0.9560 | 0.0164 |
| Web join + text | 0.9939 | 4.4 h | 179 | 0.9563 | 0.0169 |

| Staff board | A | Down / month |
|---|---:|---:|
| Cloud only | 0.9757 | 17.7 h |
| With offline PWA, naive parallel | 0.9995 | 22 min |
| **With offline PWA, laptop shared by both paths** | **0.9991** | **41 min** |
| With offline PWA, worst case (outages fully correlated) | 0.9795 | 14.9 h |

### Against the draft targets

The requirements matrix being drafted for #5 proposes two availability targets (IDs not final). Staff board: at least 99.8 % of clinic hours. Cloud path: at least 96 %. **Both are met** by the offline-board figure (0.9989) and by every patient channel (0.983 or better), even on the free demo host. The board target is **not** met in the correlated worst case (0.9795). That is why the router belongs on the UPS.

### What the numbers say

1. **The offline board is the biggest gain in the system.** On the demo host it takes the board from 0.966 (about 25 h down a month, roughly three clinic days) to 0.9989 (49 min). No other single change comes close, because the clinic's own connection, at 0.977, is the weakest part anywhere in the system. This is the evidence behind moving the offline board back to Must ([scope decision](../../decisions/2026-11-23-cut-scope-to-fit-milestone-2.md), F11).
2. **The proposal's figure holds up.** The proposal estimated 0.9989 (§6). With sourced and measured inputs, and the shared laptop modelled properly, we get 0.9989 on the demo host and 0.9991 on a paid host.
3. **The shared laptop matters, and so do correlated outages.** Both board paths run on one laptop, so it is a single point of failure: the naive parallel figure (0.9993) is too optimistic. The bigger threat is a long power cut. If the router has no power, the cloud path is down at the same moment the laptop's battery runs out, so the two paths fail together. In the worst case, where every local failure falls inside a clinic outage, the pair is only as good as its better path: 0.9795. **The real figure lies between 0.9795 and 0.9989.** Putting the router on the same UPS as the laptop moves it towards the upper end. This is the common-cause caveat the proposal promised to measure.
4. **Patient channels are limited by the host and the mobile network, not by our code.** Our own containers (web app, API, PostgreSQL, worker) together cost about 25 min a month. The free demo host costs 7.3 h, and the patient's network 3.6 h. Moving to a host with an SLA cuts USSD downtime from 12.4 h to 5.2 h a month.
5. **USSD is the weakest patient channel** (0.9929 on a paid host), because Africa's Talking's USSD had a 1.4 % month in February 2026. Web join is slightly better (0.9944), but it needs mobile data and a smartphone, which the primary persona may not have.
6. **Texts are at least once, not exactly once.** The SMS path's availability (0.9943) says when a text can go out, not whether it arrives once. Duplicates are covered by the [outbox decision](../../decisions/2026-11-24-outbox-worker-is-a-separate-polling-process.md) and the fault-injection test.
7. **Reliability over a month is low on every chain** (R(month) = 0.03 to 0.07): almost every month will see at least one failure somewhere. Availability stays high only because repairs are quick. So MTTR is the lever: automatic restarts, health checks, and the offline board taking over while the cloud is repaired. Over a clinic day, the patient paths run without failure 96–97 % of the time.

## Measured figures

Run on 3 Dec 2026 on a laptop (Apple M3, 24 GB), with PostgreSQL 16 in Docker and one uvicorn process. The code was the queue backend in [PR #70](https://github.com/ASU-MICS-2028/se-company-a-capstone/pull/70) with the web join from [PR #81](https://github.com/ASU-MICS-2028/se-company-a-capstone/pull/81) on top (commit `ab39fdb`), because `main` serves only `/health` so far. These are laptop figures, not the demo host. Re-run on the host after deployment, and add those numbers next to these.

### 1. Load test: join and call-next

[`locustfile.py`](locustfile.py): 20 simulated users for 60 s, 3 patients to every 1 staff member, each waiting 0.5–1.5 s between actions, across 4 seeded clinics. A patient joins from the web, then reads the ticket. A staff member issues a desk ticket, calls the next patient and marks them seen. The web rate limits were raised for the run (`TWEN_WEB_*`), because the per-address limit would otherwise answer 429 by design.

| Operation | Requests | Failures | Median (ms) | 95th pct (ms) | 99th pct (ms) |
|---|---:|---:|---:|---:|---:|
| `joinFromWeb` | 828 | 0 | 18 | 81 | 370 |
| `getWebTicket` | 827 | 0 | 6 | 24 | 52 |
| `createTicket` (desk) | 282 | 0 | 18 | 110 | 480 |
| `callNext` | 282 | 0 | 12 | 65 | 150 |
| `markSeen` | 282 | 0 | 11 | 53 | 86 |
| **All** | **2,501** | **0** | **12** | **66** | **150** |

That is 41.8 requests a second with no errors. One district OPD sees about 150 patients before noon (survey B1), which is about one join every 1.6 minutes, so this run's 13.8 joins a second is about 1,300 times one clinic's morning join rate. **Measured: 2,501 of 2,501 requests succeeded (100 %), with a 95th percentile of 66 ms**, inside the performance targets in the [test plan](test-plan.md): 500 ms at the 95th percentile for staff actions, and 2 s for a join.

### 2. Recovery time (measured MTTR for restarts)

With a small timing loop (not committed), we killed the API process (`SIGKILL`) and started it again, five times, timing from the kill to the first `{"database":"ok"}` from `/health`. Then we restarted the PostgreSQL container five times and timed it the same way.

| Fault | Runs (s) | Mean | Max |
|---|---|---:|---:|
| API process killed and restarted | 0.49, 0.43, 0.36, 0.41, 0.43 | 0.42 s | 0.49 s |
| PostgreSQL container restarted | 0.44, 0.56, 0.55, 0.36, 0.32 | 0.44 s | 0.56 s |

A restart takes under a second, so restarts are not what drives MTTR. Noticing the fault and acting on it is. That is why the API and PostgreSQL MTTRs above are minutes, not seconds, and why the Compose file needs `restart: unless-stopped` and a health check, so nobody has to notice.

**Found while measuring:** while PostgreSQL is down, or in the second after it comes back, `POST /web-tickets` answers **500**, not 503. In one run, 2 of 3 joins sent straight after a restart failed before the third succeeded. Nothing is lost (the patient can retry, and the Idempotency-Key makes the retry safe), but the contract's problem responses would let a client say "try again in a moment". Joseph to raise it with the backend owner on #8. The test plan lists it as a system test.

### How to repeat both

```bash
# From backend/ on a branch with the queue API (PR #70 and #81, or main once they merge)
export TWEN_DB_PORT=5433 DATABASE_URL=postgresql://postgres:postgres@localhost:5433/twen_test
docker compose up -d --wait && alembic upgrade head
for i in 1 2 3 4; do python -m app.seed load-$i "Load test OPD $i" B staff-load-$i; done   # note each token
TWEN_WEB_JOINS_PER_ADDRESS_PER_HOUR=1000000 TWEN_WEB_JOINS_PER_ADDRESS_PER_MINUTE=1000000 TWEN_WEB_READS_PER_ADDRESS_PER_MINUTE=1000000 \
  TWEN_WEB_TICKETS_PER_DAY=100000 uvicorn app.main:app --port 8000 &
pip install locust
TWEN_LOAD_CLINICS="load-1:<token1>,load-2:<token2>,load-3:<token3>,load-4:<token4>" \
  locust -f ../docs/quality/locustfile.py --host http://localhost:8000 --headless -u 20 -r 5 -t 60s --only-summary
# Recovery: kill the uvicorn process, start it again, and time until curl localhost:8000/health shows "database":"ok".
#           Then: docker compose restart db, and time the same way.
```

Never commit the tokens. `pytest` empties the tables, so seed again after a test run.

## Still to measure (before the paper's evaluation)

- **On the deployed host:** the same load test and an uptime check. Ping `/health` every minute from outside (a free uptime monitor) from deployment to 18 Dec, and report the measured A next to the assumed 0.99.
- **The fault-injection test** (a Should in the scope decision): stop the SMS adapter, and then the network, and count delayed and duplicate texts.
- **The offline board, end to end:** pull the network during a session, keep calling patients, reconnect, and time the replay (acceptance test AT-08 in the [test plan](test-plan.md)).
- **Clinic outage length:** ask the staff who answered survey B how long a typical cut lasts. That replaces the assumed 4 h MTTR, which drives the cloud-only board figure.

## For the paper's evaluation

Cite these as "computed in `docs/quality/availability.py` from sourced, assumed and measured inputs (Table X)", with the component table as the table:

- Staff board: **0.966 cloud only → 0.9989 with the offline PWA** on the demo host (0.976 → 0.9991 on a paid host). The worst case under fully correlated power outages is 0.9795.
- Patient channels on a paid host: USSD join 0.9929, web join 0.9944, "come now" SMS 0.9943, join plus text 0.992–0.994.
- Measured: 2,501 of 2,501 requests served under a 60 s load test, 95th percentile 66 ms. Process and database restarts recover in under 0.6 s.
- Threats to validity: most of our own MTBFs are assumptions. The status page undercounts telco-side incidents. The clinic MTTR is unmeasured. Independence is assumed except where modelled.
