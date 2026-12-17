#!/usr/bin/env bash
# Start a throwaway local Twɛn for the simulated-user run: PostgreSQL on 5439 (its own Compose project, so no other
# database is touched), one uvicorn process as on the VM, and the production build served by `vite preview` with
# the /api proxy. No SMS worker and no USSD_GATEWAY_APP_ID: nothing can text anyone.
#   experiment/simulated-users/stack.sh start [ENV=VALUE ...]   e.g. TWEN_WEB_JOINS_PER_ADDRESS_PER_HOUR=100000
#   experiment/simulated-users/stack.sh stop                     stops the API and preview, deletes the database
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/../.." && pwd)"
RUN="${TMPDIR:-/tmp}/twen-sim"; mkdir -p "$RUN"
export DATABASE_URL="postgresql://postgres:postgres@localhost:5439/twen_test"
stop() { for f in "$RUN"/*.pid; do [ -f "$f" ] && kill "$(cat "$f")" 2>/dev/null || true; rm -f "$f"; done; }
if [ "${1:-}" = stop ]; then stop; (cd "$ROOT/backend" && docker compose -p twen-sim down -v); exit; fi
shift || true
stop
(cd "$ROOT/backend" && TWEN_DB_PORT=5439 docker compose -p twen-sim up -d --wait)
cd "$ROOT/backend"
[ -d .venv ] || { python3 -m venv .venv; .venv/bin/pip install -q -r requirements.txt; }
.venv/bin/alembic upgrade head
# Fresh throwaway passwords and gateway secret every start: local only, written to $RUN (outside the repo).
for r in NURSE RECORDS ADMIN; do export "TWEN_PASSWORD_$r=$(python3 -c 'import secrets;print(secrets.token_urlsafe(12))')"; done
export USSD_GATEWAY_SECRET="$(python3 -c 'import secrets;print(secrets.token_urlsafe(24))')"
.venv/bin/python -m app.seed accounts demo-opd "Demo District Hospital OPD" B > /dev/null
printf 'NURSE=%s\nRECORDS=%s\nADMIN=%s\nUSSD=%s\n' "$TWEN_PASSWORD_NURSE" "$TWEN_PASSWORD_RECORDS" "$TWEN_PASSWORD_ADMIN" "$USSD_GATEWAY_SECRET" > "$RUN/secrets"
chmod 600 "$RUN/secrets"
env "$@" .venv/bin/uvicorn app.main:app --port 8000 --log-level warning > "$RUN/api.log" 2>&1 & echo $! > "$RUN/api.pid"
cd "$ROOT/frontend"
[ -d dist ] || VITE_API_BASE_URL=/api npx vite build
npx vite preview --port 4173 --strictPort > "$RUN/web.log" 2>&1 & echo $! > "$RUN/web.pid"
for _ in $(seq 1 40); do curl -sf localhost:8000/health >/dev/null && curl -sf localhost:4173/join >/dev/null && break; sleep 0.5; done
curl -sf localhost:8000/health && echo " stack up: http://localhost:4173"
