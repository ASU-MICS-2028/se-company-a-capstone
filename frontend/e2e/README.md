# Experiment harness: Playwright + Toxiproxy

The harness for the offline board experiment ([plan, PR #92](https://github.com/ASU-MICS-2028/se-company-a-capstone/pull/92)).
Playwright drives the real board build like a nurse. Toxiproxy sits between the board and the API and breaks the link
for real: refused connections, replies lost after the API has acted, flapping, and measured MTN/Telecel conditions.

It is its own npm package, so it never touches `frontend/package.json`.

## What each file does

| File | What it does |
|---|---|
| `lib/board.ts` | The board, driven by button names (Check in A-012, Call next patient, Mark done…). Writes every intended tap to `intended`. |
| `lib/tapLog.ts` | What the board saved: its outbox writes, read from IndexedDB, so the board needs no test hooks. |
| `lib/oracleLog.ts` | The oracle's input `taps.csv` (`key,action,ticket_id,occurred_at`), built from the harness's own taps and times. The board adds only keys and ticket UUIDs; any tap it saved on the wrong ticket, action or time (over 1 s) is a mismatch and fails the run. |
| `lib/script.ts` | The seeded "nurse": plans every tap (which ticket, which action) from the starting queue before the run, then taps it. Same seed → same tickets in the outage run and its reference run; a step whose ticket is gone is skipped and counted. |
| `lib/toxiproxy.ts` | A small client for Toxiproxy's HTTP API. |
| `lib/faults.ts` | The four faults: `cut`, `lost-replies`, `flapping`, `measured`. Stopping a fault always resets the link. |
| `lib/trace.ts` | Reads a probe CSV from `scripts/network_probe.py` (#94) into slots for the `measured` fault. |
| `lib/grid.ts` | The 16 core-grid cells, the ablation settings (`VITE_ABLATE_*`) and run seeds. |
| `lib/stack.ts` | Toxiproxy set-up per run, and the list of what is missing before the experiment can run. |
| `toxiproxy/` | `compose.yaml` and the starting proxy: board → `localhost:18000` → API on the host `:8000`. Control API on `:8474`. |
| `tests/unit/` | The harness's own tests (fault code against a fake Toxiproxy, trace parsing, grid, CSV). |
| `tests/smoke/` | The harness driving the real board build, against the mock API. |
| `tests/experiment/` | The core grid, and a check that a 502 keeps a tap pending and resends it with the same key. Skip themselves, saying what is missing. |

Test files end in `.pw.ts`, not `.test.ts`: the board's Vitest runs every `*.test.ts` and `*.spec.ts` under `frontend/`.

## Run it

From `frontend/e2e/`, with the board's own dependencies installed (`npm ci` in `frontend/`):

```bash
npm ci
npm run test:unit        # 28 tests, under a second, no browser
npm run test:smoke       # builds the board, drives it in Chromium
```

To smoke-test another branch of the board (e.g. the offline board), point at its checkout:

```bash
TWEN_BOARD_DIR=/path/to/other/checkout/frontend TWEN_BOARD_PORT=4174 npm run test:smoke
```

## Run the experiment (once the backend and #18 are in)

```bash
docker compose -f toxiproxy/compose.yaml up -d                 # Toxiproxy
# the API on the host at :8000, see backend/README.md
TWEN_API_URL=http://localhost:8000 \
TWEN_CELLS=cut-5,lost-replies-25 TWEN_RUNS=3 \
npm run test:experiment
```

| Setting | Meaning | Default |
|---|---|---|
| `TWEN_API_URL` | The API, reached directly (for the health check) | none: the experiment skips |
| `TWEN_API_VIA_PROXY` | Where the board's `/api` goes (its preview server's `TWEN_API_TARGET`): Toxiproxy's listen port | `http://localhost:18000` |
| `TWEN_STAFF_TOKEN` | The staff token, passed to the build as `VITE_STAFF_TOKEN` (from `python -m app.seed`) | none |
| `TWEN_API_UPSTREAM` | The API as Toxiproxy reaches it | `host.docker.internal:8000` |
| `TOXIPROXY_URL` | Toxiproxy's control API | `http://localhost:8474` |
| `TWEN_CELLS` | Cells to run, comma-separated | all 16 |
| `TWEN_RUNS` | Runs per cell | 25 |
| `TWEN_GAP_MS` | Pause between taps | 1000 |
| `TWEN_TRACE`, `TWEN_TRACE_SPEED` | Probe CSV for the `measured` fault, and replay speed. Each run starts at a row picked by its seed, so runs sample the whole day | none, 1 |
| `TWEN_ABLATION` | `A1`…`A4`: builds the board with one rule switched off | none |
| `TWEN_FRESH_DB_CMD` | Command that gives each run a fresh database (Eric). **Required**: without it the reference run starts from a different queue | none: the experiment skips |
| `TWEN_EXPORT_CMD` | Command that exports a run's events; `{run}` is the run id (Eric) | none |
| `TWEN_CLOUD_CMD` | The cloud-side script (joins, cancels) started during the outage; gets `TWEN_SEED` | none |

Each run writes `runs/<cell>/<run>/` (and `<run>-ref/` for the no-outage reference): `taps.csv` for the oracle,
`board-outbox.csv` (what the board saved), `mismatches.json`, `intended.json`, and `metrics.json` with the catch-up time and the conflicts shown. Counts and keys only: no phone numbers.

## Known limits

- **Not yet run against real Toxiproxy.** The fault code is tested against a fake of its HTTP API. The first real run is the pilot.
- **The browser sees a 502, not a dropped connection.** The board calls `/api` on its own server (#18; the backend has
  no CORS), and that server's proxy talks to Toxiproxy. So a cut or a lost reply reaches the board as a 502/504 from
  the preview server. The board treats any 5xx as "no connection, try later", the same as a network error, so the
  outbox behaves the same. The paper should say the fault is injected between the board's server and the API.
- **The ablation settings are named here but not read by the board yet.** That code goes in the board's outbox (#78)
  once it merges.
