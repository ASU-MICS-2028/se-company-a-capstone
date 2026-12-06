# Test plan (#11)

**Owner:** Joseph Etse (quality). **Status:** v1, 3 Dec 2026. Reviewed at each sprint review, and updated when a feature lands or the requirements matrix (#5) merges.

This plan says what we test, at which level, with which tools, who runs it, and when a level counts as done. It covers both halves of V&V ([verification versus validation](../../knowledge/verification-versus-validation.md)). Validation is the user and acceptance tests. Verification, in our case, is checking the queue rules cell by cell against the state table in the contract. We don't do formal proofs, and the paper will say so.

## 1. Scope

**In scope:** what the [scope decision](../../decisions/2026-11-23-cut-scope-to-fit-milestone-2.md) lists as Must, for one clinic and one queue:

- Joining by USSD, the web page and the desk
- The "come now" SMS through the outbox
- The staff board: call next, arrived, seen, no-show, recall, priority override with a reason
- The offline board and its replay
- Predicted waits from the baselines
- The midnight close
- The synthetic data generator

Shoulds (service status, the live learned model, fault injection) are tested if they are built. Twi is not built: Joseph set English only on 3 Dec, so there is no Twi test.

**Out of scope:** real handsets on live networks, real patient data, more than one clinic, and load beyond the pilot sizes in §7. **There is no SMS join.** Contract v0.2 has no inbound-SMS operation, and the scope decision names USSD, web and desk as the ways to join. SMS is outbound only (the "come now" text, AT-05). Joseph confirmed this on 3 Dec: patients cannot join, check, cancel or reply by SMS.

## 2. Test levels

| | Unit | Integration | System (end to end) | Acceptance |
|---|---|---|---|---|
| **Checks** | One function or component on its own: queue rules, phone and travel-band parsing, status words, the generator, the baselines, the offline command log | Parts working together: API with PostgreSQL 16, migrations, the API against the contract (drift tests), the frontend against the mock built from the contract, the board's outbox against IndexedDB | A whole feature through the real containers, as a user does it ([end-to-end testing](../../knowledge/end-to-end-testing.md)): USSD in the Africa's Talking sandbox → API → board → SMS | The Given/When/Then scenarios in §5, run by people against the deployed demo; usability with SUS (#30) |
| **Tools** | pytest (backend, intelligence), Vitest + Testing Library (frontend), unittest (repo scripts) | pytest with a real PostgreSQL 16 and FastAPI's TestClient; Vitest with `fake-indexeddb`; Redocly lint on `openapi.yaml` | Playwright for the board and patient page (to add, #18); the Africa's Talking simulator for USSD and SMS; locust for load ([`locustfile.py`](https://github.com/ASU-MICS-2028/se-company-a-capstone/pull/88)) | A checklist run in a sprint review; SUS questionnaire; screen recording as evidence |
| **Who** | Whoever writes the code, in the same PR: Eric (backend), Kobina (frontend), Henry (intelligence) | Same authors; the reviewer reruns them | Joseph, with the owner of each part; Micheal for the demo rehearsal | Joseph runs the checklist. The Product Owner (the instructor) accepts it at the sprint review. Liza runs the user tests (#30) |
| **When** | Every push (CI) | Every push (CI) | Each integration step in Sprint 3–4 (#18), and before 10 Dec and 18 Dec | Sprint review; the 10 Dec demo; before the 18 Dec talk |
| **Entry** | The code compiles and lints | The contract operation is frozen (v0.2 or v0.2.1). PostgreSQL 16 is running (compose locally, the service container in CI) | Unit and integration tests are green on `main`; the feature is deployed to the demo host or to localhost with the sandbox; seed data loaded (synthetic only) | System tests for the flow pass; the scenario is written in §5 |
| **Exit** | All pass. A bug fix adds the test that would have caught it | All pass. No route outside the contract (drift test) | Every §5 scenario that the feature touches passes twice in a row. No open bug of severity 1 or 2 (below) | Every Must scenario passes. The PO accepts. SUS at least 68 (draft target, #5) |

**Bug severity.** 1: a patient loses their place, gets two tickets, or data leaks. 2: a Must flow fails with no workaround. 3: a workaround exists. 4: cosmetic. Bugs are GitHub issues with the `bug` label. Severity 1 and 2 block a release.

## 3. Environments

| Environment | What runs | Used for |
|---|---|---|
| **CI: GitHub Actions** | `checks.yml`: front matter, the repo's unittest suite, and the no-`index.md` rule. `code.yml`: ruff and pytest for `backend/` and `intelligence/` on Python 3.12 with a **PostgreSQL 16 service container** (`postgres:16`, database `twen_test`); eslint, `tsc`, Vitest and the build for `frontend/` on Node 22; Redocly lint of `openapi.yaml`. Runs on every PR and every push to `main`. With `CI=true`, a missing database fails the tests instead of skipping them | Unit and integration |
| **Laptop** | `backend/compose.yaml` (PostgreSQL 16, same credentials as CI; `TWEN_DB_PORT=5433` if 5432 is taken), uvicorn, Vite dev server, an ngrok tunnel for Africa's Talking callbacks ([hosting decision](../../decisions/2026-11-24-dev-tunnel-and-an-always-on-free-demo-host.md)) | Development, system tests, load tests |
| **Africa's Talking sandbox** | USSD simulator and sandbox SMS. No real messages, no cost | System and acceptance tests for USSD and SMS |
| **Demo host** | Oracle Cloud Always Free VM running the Compose file: Caddy, API, outbox worker, PostgreSQL 16 (Azure for Students as the fallback) | Acceptance, the demo, the uptime and load measurements in [availability and reliability](https://github.com/ASU-MICS-2028/se-company-a-capstone/pull/88) |

**Test data** is synthetic only: phone numbers in a test range, clinics named "Demo" or "Load test", and days from `intelligence/generator.py`. No real patient data ([risk R9](risk-register.md)).

## 4. Automated tests that exist today

**How counted:** by running each suite on 3 Dec 2026 against `origin/main` (`93a723d`), and against the heads of the open PRs that add tests. The counts are tests run, so a parametrised test counts once per case.

### On `main`

| Suite | Runner | Files | Tests | Result | What it covers |
|---|---|---:|---:|---|---|
| Repo checks (`tests/`) | `python3 -m unittest discover -s tests` | 2 | 5 | 5 pass | Index builder and front matter; no AI-use row says "not yet checked" |
| Backend (`backend/tests`) | `pytest -q` with PostgreSQL 16 | 4 | 9 | 9 pass | `/health` up and database down (200 vs 503); only `postgresql://` URLs; migrations up and down; **contract drift**: the app serves only routes in `openapi.yaml` |
| Intelligence (`intelligence/tests`) | `pytest -q` | 1 | 21 (14 functions, some parametrised) | 21 pass | Generator: same seed gives the same day; nobody seen before arriving; one patient per doctor at a time; opening hours; Monday effect; bad settings refused |
| Frontend (`frontend/src/**/__tests__`, `App.test.tsx`) | `npm test` (Vitest) | 10 | 125 | 125 pass on Node 22 (CI) | Mock API built from the contract (46: `mock`, `mock-writes`, `mock-patient`), contract types (4), patient pages (21), phone and travel parsing (16), staff queue page (11), staff actions (18), status words (8), app shell (1) |
| **Total on `main`** | | **17** | **160** | **all pass** | |

Lint and type checks also run in CI: ruff (Python), eslint and `tsc` (frontend), and Redocly (contract).

**Local note:** on Node 26, one patient-page test fails, because Node's own `localStorage` replaces jsdom's. Run `NODE_OPTIONS=--no-experimental-webstorage npm test`, or use Node 22 as CI does. With that flag, all 125 pass.

### In open PRs (counted at each PR's head)

| PR | Suite | Tests at head | Added | What the new tests cover |
|---|---|---:|---:|---|
| #70 queue backend | backend | 106 | +97 (`test_queue.py`) | One test per cell of the state table; call-next skips patients still travelling; **two nurses calling at once get different patients**; Idempotency-Key replays; overrides with reasons; recall; **midnight close**; staff token; no phone in the logs |
| #81 web join (stacked on #70) | backend | 124 | +18 (`test_web.py`) | Web join in the same queue; one ticket per phone across channels; public fields only; rate limits and 429 |
| #72 baselines | intelligence | 37 | +16 (`test_baselines.py`) | Naive and M/M/c predictors scored on simulated days |
| #78 offline board, step 1 | frontend | 173 (+1 skipped) | +48 | Offline outbox: **replay in order with the same keys**, refused replays listed, a 500 keeps the tap, a reload keeps the queue, yesterday's taps are listed and not sent, real IndexedDB |

When these merge, `main` will have about 339 tests: 5 repo, 124 backend, 37 intelligence and 173 frontend (plus 1 skipped), before #83 and #84 add more.

### Gaps (no automated test yet)

- USSD callback (#53), outbox worker and SMS (#52), predictor port served by the API (#51, PR #82), service status (#54). Each needs unit and integration tests in its own PR, with a fake SMS and USSD adapter behind the port.
- **No browser end-to-end test.** Add Playwright in #18 for AT-02, AT-06 and AT-08.
- **Found while measuring (PR #88):** while PostgreSQL is down, `POST /web-tickets` answers 500, not 503 with `Retry-After`. Add a system test once the backend owner decides the answer.

## 5. Acceptance tests

Each scenario is run by a person against the demo, and automated where the "Automated by" column says. Clinic "Demo District Hospital OPD", prefix B, synthetic phones only.

### AT-01 Join by USSD (`ussdCallback`, F2, F10)

- **Given** the clinic is open and phone +233 20 000 0001 has no active ticket
- **When** the patient dials the code and picks 1 (English), 1 (Join) and 2 (15–30 min)
- **Then** the last screen is an `END` reply of at most 160 characters with a code like `B-047`, the position and a time range, ending "We will SMS you when to leave."
- **And** a `waiting` ticket with channel `ussd` and travel band `15_30` is in the queue, with a `joined` event
- **And when** the same phone dials again, or the provider retries a step, **then** the same ticket is shown and no second ticket exists
- **And** each step answers within 10 s, the provider's limit. The 95th-percentile time is measured and recorded; its target is to be measured (TBD)
- *Automated by:* #53 (to come). The one-ticket-per-phone rule is covered by `test_one_active_ticket_per_phone` (#70).

### AT-02 Join from the web page (`joinFromWeb`, `getWebTicket`, F10, F14)

- **Given** a smartphone browser on the patient page, and a phone with no active ticket
- **When** the patient enters +233 20 000 0002, picks "30–60 min" and taps Join
- **Then** a status page opens with the code, the position, the expected time range and when to leave
- **And** the ticket is in the same queue as USSD and desk tickets, in the order issued
- **And when** the same phone joins again, **then** it gets a 409 that names no other ticket
- **And when** the reply is lost and the page retries with the same `Idempotency-Key`, **then** it gets the same ticket
- *Automated by:* `test_web.py` (#81), `patient-pages.test.tsx`; Playwright in #18.

### AT-03 Join at the desk (`createTicket`, F4, F13)

- **Given** a staff member signed in to the board, and a walk-in patient with no phone
- **When** staff tap "Desk ticket" with no phone number
- **Then** the board shows a code to write on a chit, and the ticket starts as `arrived`, in issue order
- *Automated by:* `test_desk_tickets_get_daily_codes_and_start_arrived` (#70), `StaffActions.test.tsx`.

### AT-04 See position and wait (`getQueue`, `getWebTicket`, USSD "Check my ticket", F1, F10)

- **Given** a waiting ticket in 5th place
- **When** staff call the next patient twice
- **Then** the patient's status page shows 3rd place within 30 s, and USSD "Check my ticket" shows 3rd place
- **And** the wait is shown as a range of clock times, never a single number
- **And** a patient can cancel from USSD "Check my ticket" → 1 (Cancel)
- *Automated by:* `test_queue_is_in_calling_order_and_call_next_skips_travellers` (#70). The wait range comes with #51.

### AT-05 "Come now" text (outbox worker, `smsDeliveryReport`, F2, F10)

- **Given** a waiting ticket with travel band `30_60`, and the predicted wait falls to 60 minutes plus the buffer
- **When** the outbox worker runs
- **Then** the ticket moves to `notified`, exactly one outbox row exists for its idempotency key, and the sandbox receives one SMS naming the clinic and the code
- **And** `holdUntil` is the send time plus 60 minutes plus the clinic's grace minutes
- **And when** a delivery report says `failed`, **then** the board shows "Text failed" in words, and staff hold the place
- **And when** the SMS provider is down for 10 minutes, **then** the queue keeps running, and the text goes out after it comes back. A duplicate is counted, not promised away (at least once)
- *Automated by:* #52 (to come), with a fake SMS adapter.

### AT-06 Staff call next (`callNext`, F5)

- **Given** the queue is B-001 (waiting, still travelling), B-002 (arrived) and B-003 (arrived)
- **When** staff tap "Call next"
- **Then** B-002 is called, and B-001 keeps first place
- **And when** two nurses tap "Call next" at the same moment, **then** they call two different patients
- **And when** a nurse double-taps, or the request is retried with the same key, **then** only one patient is called
- **And** the tap answers within 500 ms at the 95th percentile
- *Automated by:* `test_queue_is_in_calling_order_and_call_next_skips_travellers`, `test_two_nurses_calling_next_at_the_same_moment_call_different_patients`, `test_call_next_retried_with_its_key_calls_one_patient` (#70); `StaffActions.test.tsx`.

### AT-07 Priority with a reason (`overridePosition`, F4, F12)

- **Given** an emergency arrives with 10 people in line
- **When** staff move the ticket to 1st place with the reason "emergency"
- **Then** it is first, and the event log records who did it and why
- **And** a "correction" without a note is refused
- *Automated by:* `test_override_moves_a_ticket_and_records_who_and_why`, `test_override_reasons` (#70); `MoveUpDialog` in `StaffActions.test.tsx`.

### AT-08 Offline board and replay (F11; PR #77, #78, #80, #84)

- **Given** the board has loaded today's queue, and then the internet is cut (router unplugged)
- **When** staff check in B-010, call next, and issue a walk-in desk ticket
- **Then** each change shows at once, the walk-in gets a code from `B-901` to `B-999`, and the bar says "Offline since … 3 changes waiting to send"
- **And when** the board reloads while still offline, **then** the queue and the waiting changes are still there
- **And when** the connection is back, **then** the changes are sent in the order made, each with its own key. The server's queue then matches the board's, and each event keeps the time staff tapped (`occurredAt`)
- **And when** the server refuses a replayed tap (the patient had cancelled by USSD meanwhile), **then** it is listed under "Couldn't apply after the outage" with the ticket as it is now, and nothing is lost silently
- **And** no new "come now" text goes out while the board is quiet or still replaying
- *Automated by:* `sync.test.ts`, `OfflineBoard.test.tsx` (#78), with more in #83 and #84. End to end with the real API after #80's backend lands; Playwright in #18.

### AT-09 Midnight close (decision #75)

- **Given** B-020 is still `waiting` at 23:59 Africa/Accra
- **When** the first request after 00:00 arrives
- **Then** B-020 is `cancelled`, with a `system` event whose reason is `end_of_day`
- **And** the same phone can join again today
- **And** an offline board left open overnight drops yesterday's copy, and lists yesterday's unsent taps instead of sending them
- *Automated by:* `test_open_tickets_close_at_midnight_and_the_phone_can_join_again`, `test_a_write_also_closes_the_old_day_first` (#70); the midnight tests in `sync.test.ts` (#78).

### AT-10 Service status today (`setServiceStatus`, F1; a Should)

- **Given** the prescriber is away today
- **When** staff set "Prescriber away" in one step
- **Then** the USSD menu shows it before "Join", and a `status_changed` event is logged
- *Automated by:* #54, if built.

## 6. Requirements mapping

The requirements matrix for #5 is being drafted in parallel in `docs/requirements/`, and its IDs are not final. Until it merges, this table keys each test to the **research findings** ([findings](../ux/research/findings.md), F1–F15), **decisions** and **contract operations** ([openapi.yaml](../architecture/openapi.yaml)). **When #5 merges, re-key the "Requirement" column to the matrix IDs** (FR/NFR), and add the matrix's traceability links back to this table.

| Requirement (source) | Unit / integration tests | Acceptance | Non-functional check (§7) |
|---|---|---|---|
| Join from any phone, no smartphone needed (`ussdCallback`; proposal, scope decision) | #53 (to come); `test_one_active_ticket_per_phone` | AT-01 | USSD step ≤ 10 s, 95th percentile to be measured; 160-character GSM-7 screens |
| Join from a smartphone (`joinFromWeb`, `getWebTicket`; F14) | `test_web.py`; `patient-pages`, `phone-travel`, `mock-patient` | AT-02 | Rate limits (429); public fields only |
| Patients with no phone join at the desk with a chit code (`createTicket`; F4, F13) | `test_desk_tickets_…`, `test_bad_desk_input_is_422_problem`; `StaffActions` | AT-03 | Accessibility: words, not colour |
| One shared queue in issue order, whatever the channel (F12, A11) | `test_a_web_join_waits_in_the_same_queue_as_everyone`, `test_state_table` | AT-02, AT-04 | Fairness: order does not depend on channel |
| Know position and wait before travelling (`getQueue`, `getWebTicket`; F1, F10) | `test_queue_is_in_calling_order…`; `QueuePage`; #51 for the range | AT-04 | Board and status page refresh ≤ 15 s / 30 s |
| Lead time depends on transport; "come now" uses the patient's band (F2, F10) | #52 (to come); `phone-travel` | AT-05 | SMS handed to provider ≤ 10 s; at least once |
| Staff work in seconds with no extra data entry (`callNext`, `markArrived`, `markSeen`; F5) | `test_two_nurses…`, `test_call_next_retried…`, `test_a_double_tap_without_a_key_moves_once`; `StaffActions`, `status` | AT-06 | Staff actions ≤ 500 ms p95 under load |
| Priority by fixed reasons, logged (`overridePosition`; F4, F12) | `test_override_…` (3 tests) | AT-07 | Audit: every change has an event with actor |
| Missed call: call again later (`recallTicket`, `markNoShow`; F13, B6) | `test_recall_…` (2 tests), `test_state_table` | AT-06 | — |
| Board keeps working through weekly outages (F11; PR #77, #80) | `sync.test`, `commands.test`, `oneTab.test`, `OfflineBoard.test` (#78) | AT-08 | Availability: board ≥ 0.998 with offline in parallel (PR #88) |
| Yesterday's tickets don't block today (decision #75) | `test_open_tickets_close_at_midnight…`, `test_a_refused_move_after_midnight_still_keeps_the_close`; midnight tests in `sync.test` | AT-09 | — |
| Prescriber in or away (`setServiceStatus`; F1) | #54 (to come) | AT-10 | — |
| Safe to repeat (`Idempotency-Key` on every write; outbox key) | `test_a_repeated_key_returns_the_first_answer`, `test_a_stored_409_replays_as_409`, `test_a_lost_reply_retried…`, `sync.test` "a lost answer is resent…" | AT-01, AT-02, AT-06, AT-08 | 0 duplicate tickets in retry tests |
| Contract is the source of truth (contract freeze decision) | `test_app_serves_only_routes_the_contract_lists`; `contract.test.ts`; Redocly lint | — | — |
| Predicted waits beat or match the baselines (research question; #9) | `test_generator.py`, `test_baselines.py` (#72) | — | Predictor ≤ 50 ms p95; MAE and ±15 min share |
| Health is measurable (`getHealth`) | `test_health_ok…`, `test_health_says_database_down…` | — | External uptime check on the demo host |

## 7. Non-functional checks

### Performance targets

These follow the draft NFRs in #5, so they are re-keyed with the rest when #5 merges.

| What | Target | How measured |
|---|---|---|
| USSD step | Never over 10 s (Africa's Talking's limit). 95th percentile: to be measured (TBD), not a committed target | locust against `/gateway/{secret}/ussd` once #53 lands; sandbox timing |
| Staff actions (desk ticket, call next, seen) | ≤ 500 ms at the 95th percentile | locust, `Staff` user |
| Web join and status page | ≤ 2 s at the 95th percentile on the API | locust, `Patient` user |
| Predictor | ≤ 50 ms at the 95th percentile over 1,000 snapshots | pytest timing in #51 |
| "Come now" SMS handed to the provider | ≤ 10 s after it is queued, at the 95th percentile | outbox timestamps in a system test |
| Board and status page show a change | ≤ 15 s (board), ≤ 30 s (status page) | Playwright, two browsers |

### Load test plan

- **Tool:** locust. The scenario file is `docs/quality/locustfile.py` (PR #88). `Patient` users join from the web and read their ticket. `Staff` users issue a desk ticket, call next and mark seen. Both use a fresh `Idempotency-Key` per write. USSD steps get added when #53 lands.
- **Runs:**

  | Run | Users | Length | Why |
  |---|---|---|---|
  | 1. Baseline, one clinic | 2 patients, 1 staff | 10 min | 150 patients before noon (survey B1) is one join every 1.6 min. This checks the normal case |
  | 2. Pilot scale-up, 10 clinics | 20 users, 3:1 | 60 s, then 15 min | The scale-up in the [budget](https://github.com/ASU-MICS-2028/se-company-a-capstone/pull/89) |
  | 3. Spike | ramp to 100 users at 10 a second | 5 min | A Monday morning rush (F6) |
  | 4. Soak | 10 users | 1 h on the demo host | Memory and connection leaks; keeps the Oracle VM above its idle rule |

- **Pass:** 0 server errors (5xx) and the p95 targets above. A 409 for a phone already in the queue, and a 429 over a rate limit, are correct answers, not failures.
- **Done so far (3 Dec, laptop, PR #81's backend):** run 2 for 60 s. 2,501 requests with 0 failures; p95 was 66 ms overall, 81 ms for join and 65 ms for call-next. Details are in PR #88. Runs 1, 3 and 4 go on the demo host after deployment.

### Accessibility (WCAG 2.2 AA)

- **Automated:** axe-core checks of the board and the patient page in Vitest or Playwright (to add in #18): 0 serious or critical violations.
- **Manual, each release:**
  - Keyboard only: every action works, and focus is visible and never hidden.
  - Every status is in words, never colour alone ("Arrived", "Late", "Text failed"; [status words decision](../../decisions/2026-11-27-staff-board-status-words.md)).
  - 200 % zoom with no lost content.
  - A screen-reader pass with VoiceOver or NVDA on join and call next.
- **USSD and SMS:** every screen and message is at most 160 characters, in English GSM-7. English only: no Twi screens (3 Dec).
- **Inclusion:** walk-ins with no phone get the same queue (AT-03). The board is tested on a desktop browser first (F14).
- **Usability:** expert review, walkthrough and SUS tests in #30. Target: mean SUS at least 68.

### Security

- Staff endpoints need a valid token, and one clinic's token can't see another clinic (`test_staff_endpoints_need_a_valid_token`, `test_a_token_for_another_clinic_finds_nothing_here`).
- Staff login: Joseph set role-based login with one seeded account per role on 3 Dec (#91). When it lands, test a good login, a wrong password, a role doing an action it may not do (403), and that passwords are stored only as hashes.
- Gateway callbacks: the secret is compared in constant time and never written to an access log. Add a test with #53 that greps the logs for the secret.
- Input validation: bad input answers 422 in problem format, and a NUL character is refused rather than causing a 500 (`test_bad_input_is_refused`, `test_a_nul_character_is_refused_not_a_500`).
- Abuse: rate limits on the public web routes (`test_joins_per_phone_are_limited` and two more).
- Dependencies: `pip-audit` on both `requirements.txt` files and `npm audit --omit=dev`, before each release. No high-severity finding is left unexplained.
- Demo host: an OWASP ZAP baseline scan against the public URL; only SSH, 80 and 443 open (hosting decision); TLS checked with `curl -v`.
- Secrets: no `.env` or token in the repo. GitHub secret scanning is on for a public repo. Reviewers check each PR.

### Privacy (Data Protection Act, 2012, Act 843)

- **Minimum data:** a ticket holds a phone number, travel band, language and timestamps. No name, no symptoms (the override note says "Never record symptoms or diagnosis").
- **No phone number in logs or public responses:** `test_a_database_error_never_logs_the_phone`, `test_the_status_page_shows_only_public_fields`, `test_a_phone_with_a_ticket_gets_a_409_that_names_nothing`. Add an automated scan of the API logs from a load-test run for `+233` numbers: 0 found.
- **Retention:** check that every ticket loses its phone number 30 days after its service day, and that the ticket and its events stay, with no phone number. Joseph set 30 days on 3 Dec (proposed decision in PR #86, citing Act 843 s.24; matches risk R10). Add the test with the clean-up job (#8).
- **Test data:** synthetic only, with the source documented (R9).

### Availability and reliability

These are computed and measured in [availability and reliability](https://github.com/ASU-MICS-2028/se-company-a-capstone/pull/88) (#12). The test-side jobs are:

- the fault-injection test: SMS provider down, then the network down (a Should)
- the offline replay timing (AT-08)
- an external uptime check of `/health` on the demo host until 18 Dec

## 8. Schedule

| When | What |
|---|---|
| Every PR | CI: unit, integration, lint, contract lint |
| Sprint 3 (to 6 Dec) | System tests for each flow as #52, #53 and #18 land; first Playwright test (AT-06) |
| 7–10 Dec | Acceptance run AT-01 to AT-09 on the demo host; load runs 1–3; accessibility pass |
| 11–14 Dec | Fault injection, soak run, uptime measurement; SUS tests (#30) |
| 17 Dec | Rehearsal: the demo flows run end to end twice, with the backup video ready (R12) |
