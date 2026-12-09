#!/usr/bin/env bash
# Play one USSD screen against the local backend started by scripts/demo.sh, as a button phone would.
#   scripts/ussd.sh <session> "<text so far>"     e.g.  scripts/ussd.sh s1 ""   then  s1 "1"   then  s1 "1*3"
# The number is the made-up demo number. Use a new session name for each new "dial".
set -euo pipefail
SECRET="${TWEN_GATEWAY_SECRET:-$(cat "${TMPDIR:-/tmp}/twen-gateway-secret")}"
curl -s "http://localhost:8000/gateway/$SECRET/ussd" --data-urlencode "sessionId=$1" \
  --data-urlencode "serviceCode=*384*1234#" --data-urlencode "phoneNumber=${PHONE:-+233244000111}" \
  --data-urlencode "text=${2:-}"
echo
