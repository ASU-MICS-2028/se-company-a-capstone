#!/usr/bin/env bash
# Play one USSD screen against the local backend started by scripts/demo.sh, as a button phone would.
# For the deployed VM set TWEN_URL=https://<your domain>/api and TWEN_GATEWAY_SECRET from deploy/.env (never shown on screen).
#   PHONE=<team phone> scripts/ussd.sh <session> "<text so far>"     e.g.  scripts/ussd.sh s1 ""   then  s1 "1"   then  s1 "1*3"
# PHONE must be a real team phone: the worker texts it when the turn is near. Use a new session name for each new "dial".
set -euo pipefail
: "${PHONE:?set PHONE to a team phone: the come-now text goes to it}"
SECRET="${TWEN_GATEWAY_SECRET:-$(cat "${TMPDIR:-/tmp}/twen-gateway-secret")}"
curl -s "${TWEN_URL:-http://localhost:8000}/gateway/$SECRET/ussd" --data-urlencode "sessionId=$1" \
  --data-urlencode "serviceCode=*384*1234#" --data-urlencode "phoneNumber=$PHONE" \
  --data-urlencode "text=${2:-}"
echo
