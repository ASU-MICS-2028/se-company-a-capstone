#!/usr/bin/env bash
# One command for the whole of Twɛn on one machine (#18): database, backend, staff board and patient page.
#
#   scripts/demo.sh          start everything, then open http://localhost:5173/staff and /join
#   scripts/demo.sh --test   start everything, run the integration tests, then stop
#
# Needs Docker, Python 3.12 and Node 22. Ctrl+C stops the backend and the frontend; the database keeps running
# (stop it with: cd backend && docker compose down -v).
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
export DATABASE_URL="${DATABASE_URL:-postgresql://postgres:postgres@localhost:${TWEN_DB_PORT:-5432}/twen_test}"
ENV_FILE="$ROOT/frontend/.env.local"   # git ignores *.local, so the token never reaches the repo
# backend/.env (git ignores it) holds the SMS key and anything else secret. A gateway secret is made for the
# session if none is set, so the USSD callback works locally (scripts/ussd.sh reads the same file).
[ -f "$ROOT/backend/.env" ] && { set -a; . "$ROOT/backend/.env"; set +a; }
export TWEN_GATEWAY_SECRET="${TWEN_GATEWAY_SECRET:-$(python3 -c 'import secrets; print(secrets.token_urlsafe(32))')}"
printf '%s\n' "$TWEN_GATEWAY_SECRET" > "${TMPDIR:-/tmp}/twen-gateway-secret"

echo "1/4 Database (PostgreSQL 16 in Docker)"
(cd "$ROOT/backend" && docker compose up -d --wait)

echo "2/4 Backend: install, migrate"
cd "$ROOT/backend"
[ -d .venv ] || python3.12 -m venv .venv
.venv/bin/pip install -q -r requirements.txt
.venv/bin/alembic upgrade head

# The database keeps only a hash of each token, so a token is printed once. Reuse the saved one if the
# backend still accepts it; otherwise seed a new staff user (a fresh id, since ids can't repeat).
token="$(sed -n 's/^VITE_STAFF_TOKEN=//p' "$ENV_FILE" 2>/dev/null || true)"
.venv/bin/uvicorn app.main:app --port 8000 > "${TMPDIR:-/tmp}/twen-uvicorn.log" 2>&1 &
BACKEND=$!
# The "come now" SMS worker (#52). Without NALO_SMS_API_KEY in backend/.env it still queues texts; sending fails.
.venv/bin/python -m app.worker > "${TMPDIR:-/tmp}/twen-worker.log" 2>&1 &
WORKER=$!
stop() { kill $BACKEND $WORKER ${FRONTEND:-} 2>/dev/null || true; }
trap stop EXIT
trap 'exit 130' INT TERM
for _ in $(seq 1 30); do curl -sf localhost:8000/health > /dev/null && break; sleep 1; done
curl -sf localhost:8000/health > /dev/null || { cat "${TMPDIR:-/tmp}/twen-uvicorn.log"; exit 1; }
if [ -z "$token" ] || [ "$(curl -s -o /dev/null -w '%{http_code}' -H "Authorization: Bearer $token" localhost:8000/clinics/demo-opd)" != 200 ]; then
  token="$(.venv/bin/python -m app.seed demo-opd 'Demo District Hospital OPD' B "staff-$(date +%s)")"
  printf 'VITE_API_BASE_URL=/api\nVITE_STAFF_TOKEN=%s\n' "$token" > "$ENV_FILE"
fi
echo "3/4 Backend up on http://localhost:8000"

cd "$ROOT/frontend"
[ -d node_modules ] || npm ci
if [ "${1:-}" = "--test" ]; then
  echo "4/4 Integration tests"
  TWEN_API_URL=http://localhost:8000 TWEN_STAFF_TOKEN="$token" npx vitest run backend.integration
  exit
fi
echo "4/4 Frontend on http://localhost:5173/staff (board) and http://localhost:5173/join (patient)"
npx vite --port 5173 --strictPort &
FRONTEND=$!
wait $FRONTEND
