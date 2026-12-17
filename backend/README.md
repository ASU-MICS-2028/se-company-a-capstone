# Backend

The Twɛn API, built to the contract in [`docs/architecture/openapi.yaml`](../docs/architecture/openapi.yaml).
The stack is the one proposed in PR #57 (not yet agreed by the team): Python 3.12, FastAPI with synchronous
endpoints, SQLAlchemy 2 with the psycopg 3 driver, Alembic migrations and PostgreSQL 16.

It serves `GET /health`, the staff board's endpoints from #50 (the clinic and its settings, desk tickets, the
queue, call-next, the ticket moves (arrived, seen, no-show, recall, cancel, override) and the event log), and the
patient web page's join and status endpoints from #59, with a predicted wait on every ticket in line (#51), and the
offline staff board's rules from contract v0.2.1 (#76): `occurredAt` on staff writes, "call this ticket", walk-ins made
offline (`B-901` to `B-999`), conflicts that carry the ticket, and holding "come now" texts while the front desk's
board is quiet or still sending. The SMS worker (#52) asks `queue.texts_on_hold()` before each send. It also serves
the USSD menu (#53): join, check and cancel from a button phone (see "USSD" below). Staff sign in with a role
account (#91) and set today's service, prescriber in or away (#54); see "Staff login and roles" below. What each move is allowed to do, cell by cell, is in
[`plans/50-tickets-queue-and-the-state-machine.md`](../plans/50-tickets-queue-and-the-state-machine.md).

## What each file does

| File | What it does |
|---|---|
| `app/main.py` | The app: `/health`, and the error handlers that answer in `application/problem+json`. |
| `app/staff_api.py` | The staff routes: the token check, what each role may do (`MAY`), `Idempotency-Key`, and turning answers into responses. Each route matches an operation in the contract. |
| `app/auth.py` | Staff sign in and out (#91): `POST /auth/login` checks the password's scrypt hash and hands out a 24-hour token; `POST /auth/logout` ends it. |
| `app/web_api.py` | The patient web page's routes: join with no login, and the ticket's status link. Rate-limited. |
| `app/ussd_api.py` | The USSD menu and every screen's text, behind two routes: Africa's Talking's form (`/gateway/{secret}/ussd`) and the class's shared code in its signed JSON (`/ussd/shared`, #120). |
| `app/gateway.py` | What the two gateway callbacks share: the path secret check, and the access-log filter that hides it. |
| `app/predictor.py` | The predictor port and its adapters (naive, M/M/c, and a stub for the learned model), with the fallback to naive. |
| `app/worker.py` | The "come now" SMS worker, a separate process: queues a text when a patient's turn is within their travel time, then sends it. |
| `app/sms.py` | Sends one SMS through the class's shared gateway. The app ID and secret come from the environment, never the repo. |
| `app/limits.py` | The in-memory rate limits for the web routes. |
| `app/queue.py` | The queue rules and every query, as plain SQL from the data model. |
| `app/seed.py` | Makes a clinic and its login accounts, one per role (`accounts`), one person's own account (`account`), or one staff user with a token, as before login. |
| `app/db.py` | The one database engine, built from `DATABASE_URL`. The API and Alembic both use it. |
| `migrations/` | Alembic. `0001` is an empty baseline; `0002` adds the queue tables, copied from `docs/architecture/data-model.md`; `0003` the offline board's (cloud counter capped at 900, `board_presence`, two event types); `0004` the SMS outbox; `0005` staff roles, passwords and sessions (#91) and `service_status` (#54). |
| `alembic.ini` | Alembic settings. It has no database URL: that comes from `DATABASE_URL`. |
| `tests/` | pytest: `/health`, the contract-drift check, the migrations, the queue (`test_queue.py`, one test per cell of the state table) the web routes (`test_web.py`) the predicted waits (`test_predictor.py`), the offline board's rules (`test_offline.py`, one test per rule and a whole outage replayed twice) the USSD menu (`test_ussd.py`, including every screen at its longest), the shared USSD code's signature and simulator rule (`test_shared_ussd.py`), the SMS worker and sender (`test_worker.py`, `test_sms.py`, with the gateway faked), staff login and roles (`test_auth.py`), and today's service in the board, the USSD menu and the texts (`test_service_status.py`). |
| `compose.yaml` | A local PostgreSQL 16 with the same user, password and database as CI. |
| `requirements.txt` | Pinned dependencies. CI installs this file plus ruff and pytest, nothing else. |
| `pytest.ini`, `ruff.toml` | Make plain `pytest -q` (in `backend/`) and `ruff check backend` (from the repo root) work as in CI. |

## Run it

You need Python 3.12 (the version CI uses) and Docker. From `backend/`:

```bash
python3.12 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt ruff pytest
docker compose up -d --wait
alembic upgrade head
uvicorn app.main:app --reload
```

Open http://localhost:8000/health. You should see `{"status":"ok","database":"ok"}`.

To use the staff endpoints you need to sign in. Make the clinic and one login account per role:

```bash
python -m app.seed accounts demo-opd "Demo District Hospital OPD" B
```

It prints a made-up password for each account once (see "Staff login and roles" below), then the board's sign-in
page takes the account and password. The old way still works, for scripts and the experiment harness: one staff user
with a token, printed once (the database keeps only its SHA-256), which acts as `admin`:

```bash
python -m app.seed demo-opd "Demo District Hospital OPD" B staff-demo
```

Send a token as `Authorization: Bearer <token>`. Never commit a token or a password, or paste one into an issue.

`compose.yaml` sets `log_error_verbosity=terse`, so PostgreSQL's own log leaves out the line that lists a refused row
(and its phone number). It still prints each error's first line, which quotes a value refused for its type, such as a
phone sent where a number is expected. Our routes check every input first, so none of them sends that. Set the same
on a hosted database. If your container is older than this setting, run `docker compose up -d`
once to recreate it.

`pytest` empties these tables before each test, so after a test run the seeded clinic and token are gone: seed again,
or give the board its own database by pointing `DATABASE_URL` at another database name.
Stop the database (`docker compose stop`) and it answers 503 with `{"status":"ok","database":"down"}`.
FastAPI also shows its own view of the API at http://localhost:8000/docs, but the contract file is the source of truth.

## Test it

With the database running, from `backend/`:

```bash
pytest -q
```

With no database, the tests that need one are skipped on a laptop. In CI (where `CI=true`) they fail instead,
because a missing database there means the pipeline is broken.

From the repo root, the way CI runs it:

```bash
ruff check backend
```

## Staff login and roles

`POST /auth/login` with `{"username": "nurse", "password": "..."}` answers with a bearer token for that account's
role, good for 24 hours or until `POST /auth/logout` ([decision](../decisions/2026-12-16-staff-roles-and-login.md),
contract v0.2.5). A wrong password and an unknown account get the same 401. Sign-in is limited to
`TWEN_LOGINS_PER_ADDRESS_PER_MINUTE` tries (default 10) per client address, then 429. Passwords are stored only as
scrypt hashes (Python's own `hashlib`, so no new package); tokens only as SHA-256.

| Action | nurse | records | admin |
|---|---|---|---|
| Read the board: the queue, the events, a ticket | yes | yes | yes |
| New walk-in, check in, cancel | yes | yes | yes |
| Call next or call this ticket, mark done, mark missed, recall, move up | yes | no | yes |
| Today's service (`PUT /clinics/{clinicId}/status`) | yes | no | yes |
| Settings (`PATCH /clinics/{clinicId}`: staff on duty, hold window) | no | no | yes |

Anything a role may not do answers 403. Another clinic's tickets answer 404, as before. A staff user made the old way
(a seeded token) is `admin`, so the experiment harness, `scripts/demo.sh` and CI keep working unchanged.

**Seed the accounts.** `python -m app.seed accounts <clinic> <name> <prefix>` makes (or resets) the accounts `nurse`,
`records` and `admin`. Each password comes from `TWEN_PASSWORD_NURSE`, `TWEN_PASSWORD_RECORDS` or
`TWEN_PASSWORD_ADMIN` if set; any that is unset is made up and printed once. Running it again sets new passwords
and signs those accounts out everywhere. Give each member of staff their own login with `python -m app.seed account <clinic> <username> <role> "<Display name>"` (password from `TWEN_PASSWORD`, or made up and printed once): on a shared `nurse` login two rooms can't tell whose patient is whose. To switch an account off: `update staff_users set active = false where id = 'records'`.

## Today's service

`PUT /clinics/{clinicId}/status` with `{"prescriberIn": false, "note": "Nurses are in."}` (nurse or admin) keeps one
row per clinic in `service_status` and logs a `status_changed` event with who set it. It counts for today only: from
midnight in Accra, `Clinic.status` is null again until someone sets it. Once set, the USSD menu's first screen
says "Doctor in today." or "Doctor away today." with as much of the note as fits the 160 characters, and while the
prescriber is away the "come now" text ends with the same words, as much as fits one 160-character text. Both
drop characters outside the GSM alphabet (Twi letters become plain ones, as in the clinic name).

## Predicted waits

Every ticket in line carries `predictedWait`, a range in minutes and the `method` that made it. `PREDICTOR` picks the
adapter: `gbm` (the default: Henry's learned model, `intelligence/models/wait_gbm.joblib`, a 10th to 90th
percentile range), `mmc` or `naive`. A queue list asks the model once for all its tickets. If the adapter fails, naive
answers, the ticket's `method` says `naive`, and the log says why. Before the day's first consultation ends, the mean service time is
`TWEN_DEFAULT_SERVICE_MINUTES` (17.5). The rules and the checks are in
[`plans/51-predictor-port-naive-and-mmc.md`](../plans/51-predictor-port-naive-and-mmc.md).

## Web limits

The two web routes have no login, so they are rate-limited. Each limit is an environment variable; the defaults are:

| Variable | Default | What it counts |
|---|---|---|
| `TWEN_WEB_JOINS_PER_ADDRESS_PER_HOUR` | 300 | Joins from one client address (as high as a clinic's web day, so a shared address is never refused) |
| `TWEN_WEB_JOINS_PER_ADDRESS_PER_MINUTE` | 30 | Joins from one client address in a minute (stops a flood) |
| `TWEN_WEB_JOINS_PER_PHONE_PER_HOUR` | 5 | Joins for one phone number |
| `TWEN_WEB_READS_PER_ADDRESS_PER_MINUTE` | 120 | Status reads from one client address |
| `TWEN_WEB_TICKETS_PER_DAY` | 300 | Web tickets per clinic per day (USSD and desk still work past it) |

Over a limit, the answer is 429 with `Retry-After` in seconds. The counts are kept in memory, so they reset when the
API restarts, and they assume one API process. Choices and risks are in
[`plans/59-web-join-and-ticket-status.md`](../plans/59-web-join-and-ticket-status.md).

### Behind a tunnel or proxy

The address limits use the client address uvicorn reports. Behind a tunnel (ngrok, cloudflared) or a proxy (Caddy),
every request comes from the proxy, so uvicorn must read the real address from `X-Forwarded-For`. It does that by
default, but only for a proxy on the same machine (`127.0.0.1` or `::1`, checked on uvicorn 0.54), which suits a tunnel run on the laptop. For a proxy
elsewhere, name its address: `uvicorn app.main:app --forwarded-allow-ips=<proxy address>`. Never use `*` on a server
that the internet can reach directly, or anyone can send a false address and dodge the limits.

## USSD

`POST /gateway/{secret}/ussd` is the callback Africa's Talking calls at each step of a USSD session. It needs two
environment variables:

| Variable | Default | What it does |
|---|---|---|
| `TWEN_GATEWAY_SECRET` | none | The secret in the callback URL. **Unset or empty, every call is refused (403).** One secret serves both gateway callbacks (`/ussd` here, `/sms-delivery` in #52). Make one with `python -c "import secrets; print(secrets.token_urlsafe(32))"`, keep it out of the repo, and never paste it in an issue. |
| `TWEN_USSD_CLINIC_ID` | `demo-opd` | The clinic the USSD code serves ([decision](../decisions/2026-12-06-the-ussd-code-serves-one-clinic-set-in-config.md)). |

uvicorn's access log shows `/gateway/{secret}/ussd`, never the secret (`app/gateway.py`). The phone number never goes
into a log, an event or a stored answer. When anything fails, the patient still gets a screen: 200 with
`END Sorry, ...`, and the log line `ussd: could not answer` ([decision](../decisions/2026-12-06-ussd-failures-answer-200-with-an-apology.md)).
The screens, their lengths and the choices behind them are in
[`plans/53-ussd-callback-and-menu.md`](../plans/53-ussd-callback-and-menu.md).

### Try it on your laptop

Start the API with a secret (`export TWEN_GATEWAY_SECRET=<your secret>` before `uvicorn`), then play a session with
curl. Use `--data-urlencode`: in a form body a bare `+` means a space. The number is made up.

```bash
U=http://localhost:8000/gateway/$TWEN_GATEWAY_SECRET/ussd
ussd() { curl -s "$U" --data-urlencode sessionId=$1 --data-urlencode "serviceCode=*384*1234#" \
           --data-urlencode phoneNumber=+233244000111 --data-urlencode "text=$2"; echo; }
ussd s1 ""      # the first screen
ussd s1 "1"     # the travel band question
ussd s1 "1*3"   # 30 to 60 minutes: the ticket
ussd s2 "2"     # a new session: check my ticket
ussd s2 "2*1"   # cancel it
```

### In the Africa's Talking sandbox (not done yet: needs an account)

1. Open an Africa's Talking account and go to its sandbox app. In the sandbox, create a USSD channel: pick a service
   code (something like `*384*1234#`).
2. Start the database and the API on your laptop as above, with `TWEN_GATEWAY_SECRET` set, and seed the clinic
   (`python -m app.seed demo-opd "Demo District Hospital OPD" B staff-demo`).
3. Start the tunnel to the API's port: `ngrok http 8000`. The free plan gives the account one fixed dev domain
   ([decision](../decisions/2026-11-24-dev-tunnel-and-an-always-on-free-demo-host.md)).
4. Set the channel's callback URL to `https://<your ngrok domain>/gateway/<your secret>/ussd`.
5. Open the sandbox's phone simulator, enter a made-up number, and dial the service code. Play a whole session: join,
   dial again (it shows the same ticket), check, cancel.
6. Check: every screen fits the simulator's display; the board shows the ticket's masked phone as `+233 24*****11`
   (so the `+` arrived); the uvicorn log shows `/gateway/{secret}/ussd`. ngrok's own inspector (`localhost:4040`)
   does show the full URL and the phone number: it runs only on your laptop, so don't share screenshots of it.

### On the class's shared code, *920*260# (#120)

Another group runs a live Nalo short code and a gateway that forwards each team's sessions
(https://kit.mesorablocks.online). The same gateway sends our texts (see "Come now" texts below). It calls `POST /ussd/shared` with JSON signed by HMAC-SHA256
([decision](../decisions/2026-12-11-answer-the-shared-ussd-code-in-its-own-signed-format.md)).

| Variable | Default | What it does |
|---|---|---|
| `USSD_GATEWAY_SECRET` | none | The secret the gateway shows **once** at registration. **Unset or empty, every call is refused (401).** Put it straight into the server's environment, never the repo or an issue. |

1. Deploy, so the API has public HTTPS (#113), or run `cloudflared tunnel --url http://localhost:8000` for a first test.
2. Register at https://kit.mesorablocks.online/#register: format **gateway**, endpoint `https://<domain>/api/ussd/shared`
   (or `https://<tunnel>/ussd/shared` straight to uvicorn). Save the app ID and the secret.
3. Set `USSD_GATEWAY_SECRET` and restart the API.
4. In the site's simulator, enter the app ID and dial. The menus show, but joining and cancelling end at "This is the
   simulator, so nothing was saved": the simulator lets anyone type any number, and the worker would text it.
5. Dial the direct code (`*920*260*N#`) on a team phone: that session is real, makes a ticket, and gets the text.
6. Open an issue at https://github.com/ASU-MICS-2028/shared-api/issues to go on the main menu, and ask for SMS in the same issue.

## "Come now" texts

The worker is its own process, next to the API ([decision](../decisions/2026-11-24-outbox-worker-is-a-separate-polling-process.md)):

```bash
set -a; . ./.env; set +a      # USSD_GATEWAY_APP_ID and USSD_GATEWAY_SECRET; git ignores .env
python -m app.worker
```

Every 2 seconds it moves each `waiting` ticket with a phone to `notified` once the earliest predicted wait is within
its travel time, queues the text in the same transaction, and sends due texts through the class gateway
(`POST https://kit.mesorablocks.online/api/apps/<app_id>/sms`, [decision](../decisions/2026-12-15-send-texts-through-the-shared-class-gateway.md)).
The gateway allows 50 texts a day per app, Ghana numbers only. It refuses with 403 until the gateway admin switches SMS on
for our app, and with 429 once the day's 50 are used; both count as a failed try, like any other refusal. Nothing is queued or sent
while the front desk board's texts are on hold (v0.2.1). A refused send is retried after 30 s, 1, 2 and 4 minutes,
then marked `failed`. A text whose patient arrived or cancelled first is never sent. Logs name the message id, never
the phone number. `scripts/demo.sh` starts the worker with the API.

Not built yet: delivery reports (the gateway offers none), so a text stays
`sent`, never `delivered`.

## The database URL

`DATABASE_URL` defaults to CI's value, `postgresql://postgres:postgres@localhost:5432/twen_test`.
Set it to use another database. A plain `postgresql://` URL is fine: `app/db.py` switches it to the psycopg 3 driver.

**Port 5432 already taken?** If PostgreSQL already runs on your machine, Compose can't use 5432. Use 5433 instead,
in the same terminal, before the commands above:

```bash
export TWEN_DB_PORT=5433
export DATABASE_URL=postgresql://postgres:postgres@localhost:5433/twen_test
```

## Add a migration

```bash
alembic revision -m "add tickets"
alembic upgrade head
```

Alembic runs `ruff check --fix` on each new migration file, so it passes CI's lint.
There are no ORM models, so write the SQL by hand: change `docs/architecture/data-model.md` first, then copy the
SQL into the migration ([decision](../decisions/2026-11-28-write-the-queue-sql-by-hand-with-no-orm-models.md)).

## Stop

```bash
docker compose down -v
```

This deletes the container and its data. The next `up` starts with an empty database.
