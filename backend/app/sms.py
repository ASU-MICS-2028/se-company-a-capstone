"""Send one SMS through the class's shared gateway, the same one that serves *920*260# (#120).

POST {GATEWAY_URL}/api/apps/<app_id>/sms with the header X-App-Secret and {"to", "message"}. It answers
{"sent": true, "job_id": ..., "remaining_today": n}. 403: SMS not switched on for our app; 422: not a Ghana number,
or the message is empty or over 459 characters; 429: the day's 50 texts are used up (resets at midnight UTC);
502: the provider refused it. Docs: https://kit.mesorablocks.online/#docs
Decision: decisions/2026-12-15-send-texts-through-the-shared-class-gateway.md

Settings, from the environment (backend/.env, which git ignores, or the server's settings; never the repo):
    USSD_GATEWAY_APP_ID   our app's ID on the gateway.
    USSD_GATEWAY_SECRET   the secret it showed once at registration, the same one that signs USSD requests.
Either unset: every send fails with SmsError, so nothing is sent.
    USSD_GATEWAY_URL      where the gateway runs. Unset: the address in GATEWAY_URL below.
"""

import json
import os
import re
import urllib.error
import urllib.request

GATEWAY_URL = os.environ.get("USSD_GATEWAY_URL") or "https://kit.mesorablocks.online"


class SmsError(Exception):
    """The gateway refused the message, or couldn't be reached. The outbox keeps the row and tries again later."""


def to_local(phone: str) -> str:
    """+233244000111, 233244000111 or 0244000111 -> 0244000111, the form the gateway's docs use."""
    digits = "".join(ch for ch in phone if ch.isdigit())
    return "0" + digits[3:] if digits.startswith("233") else digits


def scrub(detail: str) -> str:
    """The gateway's error text goes into last_error and the log, so hide any phone number it might echo (#116)."""
    return re.sub(r"\d{9,}", "<number>", detail)


def send(phone: str, message: str, timeout: float = 30) -> str:
    """Send one text. Returns the gateway's job id; raises SmsError on any failure. Never logs the secret or the number."""
    app_id = os.environ.get("USSD_GATEWAY_APP_ID", "")
    secret = os.environ.get("USSD_GATEWAY_SECRET", "")
    if not app_id or not secret:
        raise SmsError("USSD_GATEWAY_APP_ID or USSD_GATEWAY_SECRET is not set")
    req = urllib.request.Request(
        f"{GATEWAY_URL}/api/apps/{app_id}/sms",
        data=json.dumps({"to": to_local(phone), "message": message}).encode(),
        headers={"Content-Type": "application/json", "X-App-Secret": secret}, method="POST")
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            data = json.loads(resp.read() or b"{}")
    except urllib.error.HTTPError as e:  # 403, 422, 429, 502: the body says why (it never echoes the secret)
        raise SmsError(scrub(f"gateway HTTP {e.code}: {e.read()[:200].decode(errors='replace')}")) from None
    except (OSError, ValueError) as e:  # network down, timeout (URLError is OSError), a body that isn't JSON
        raise SmsError(f"gateway unreachable: {type(e).__name__}: {e}") from None
    if data.get("sent") is not True:
        raise SmsError(scrub(f"gateway did not send: {json.dumps(data)[:200]}"))
    return str(data.get("job_id", ""))
