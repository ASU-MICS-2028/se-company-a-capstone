# Backend

The Twɛn API, built to the contract in [`docs/architecture/openapi.yaml`](../docs/architecture/openapi.yaml).
The stack is the one proposed in PR #57 (not yet agreed by the team): Python 3.12, FastAPI with synchronous
endpoints, SQLAlchemy 2 with the psycopg 3 driver, Alembic migrations and PostgreSQL 16.

It serves `GET /health`, the staff board's endpoints from #50 (the clinic and its settings, desk tickets, the
queue, call-next, the ticket moves (arrived, seen, no-show, recall, cancel, override) and the event log), and the
patient web page's join and status endpoints from #59, with a predicted wait on every ticket in line (#51), and the
offline staff board's rules from contract v0.2.1 (#76): `occurredAt` on staff writes, "call this ticket", walk-ins made
offline (`B-901` to `B-999`), conflicts that carry the ticket, and holding "come now" texts while the front desk's
board is quiet or still sending. The SMS worker (#52) asks `queue.texts_on_hold()` before each send. USSD
(#53), the SMS outbox (#52) and service status (#54) come next, so `smsStatus`, `holdUntil` and `Clinic.status` are
null for now. What each move is allowed to do, cell by cell, is in
[`plans/50-tickets-queue-and-the-state-machine.md`](../plans/50-tickets-queue-and-the-state-machine.md).

## What each file does

| File | What it does |
|---|---|
| `app/main.py` | The app: `/health`, and the error handlers that answer in `application/problem+json`. |
| `app/staff_api.py` | The staff routes: the token check, `Idempotency-Key`, and turning answers into responses. Each route matches an operation in the contract. |
| `app/web_api.py` | The patient web page's routes: join with no login, and the ticket's status link. Rate-limited. |
| `app/predictor.py` | The predictor port and its adapters (naive, M/M/c, and a stub for the learned model), with the fallback to naive. |
| `app/limits.py` | The in-memory rate limits for the web routes. |
| `app/queue.py` | The queue rules and every query, as plain SQL from the data model. |
| `app/seed.py` | Makes a clinic and a staff user, and prints the staff token once. |
| `app/db.py` | The one database engine, built from `DATABASE_URL`. The API and Alembic both use it. |
| `migrations/` | Alembic. `0001` is an empty baseline; `0002` adds the queue tables, copied from `docs/architecture/data-model.md`; `0003` the offline board's (cloud counter capped at 900, `board_presence`, two event types). |
| `alembic.ini` | Alembic settings. It has no database URL: that comes from `DATABASE_URL`. |
| `tests/` | pytest: `/health`, the contract-drift check, the migrations, the queue (`test_queue.py`, one test per cell of the state table) the web routes (`test_web.py`) the predicted waits (`test_predictor.py`) and the offline board's rules (`test_offline.py`, one test per rule and a whole outage replayed twice). |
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

To use the staff endpoints you need a token. Login is out of scope, so make a clinic and a staff user:

```bash
python -m app.seed demo-opd "Demo District Hospital OPD" B staff-demo
```

It prints a token once (the database keeps only its SHA-256). Send it as `Authorization: Bearer <token>`.
Never commit a token or paste it into an issue.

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

## Predicted waits

Every ticket in line carries `predictedWait`, a range in minutes and the `method` that made it. `PREDICTOR` picks the
adapter: `naive` (the default), `mmc`, or `gbm` (a stub until Henry's model ships, so naive answers). If the adapter
fails, naive answers and the log says why. Before the day's first consultation ends, the mean service time is
`TWEN_DEFAULT_SERVICE_MINUTES` (17.5). The rules and the checks are in
[`plans/51-predictor-port-naive-and-mmc.md`](../plans/51-predictor-port-naive-and-mmc.md).

## Web limits

The two web routes have no login, so they are rate-limited. Each limit is an environment variable; the defaults are:

| Variable | Default | What it counts |
|---|---|---|
| `TWEN_WEB_JOINS_PER_ADDRESS_PER_HOUR` | 60 | Joins from one client address |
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
