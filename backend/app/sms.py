"""Send one SMS through Nalo (#52). Ported from the Nalo adapter we already run in production elsewhere.

Nalo's JSON API: POST {NALO_URL}/send-message/ with the auth key in the body. Status "1701" means accepted;
any other status is an error. Docs: https://documenter.getpostman.com/view/7705958/Uyr7Hydn

Settings, from the environment (put them in backend/.env, which git ignores, and never in the repo):
    NALO_SMS_API_KEY    the key from the Nalo client portal. Unset: every send fails with SmsError.
    NALO_SMS_SENDER_ID  the approved sender ID (WSB).
"""

import json
import os
import re
import urllib.error
import urllib.request

NALO_URL = "https://sms.nalosolutions.com/smsbackend/Resl_Nalo"


class SmsError(Exception):
    """Nalo refused the message, or couldn't be reached. The outbox keeps the row and tries again later."""


def to_msisdn(phone: str) -> str:
    """+233244000111 or 0244000111 -> 233244000111, the form Nalo wants."""
    digits = "".join(ch for ch in phone if ch.isdigit())
    return "233" + digits[1:] if digits.startswith("0") else digits


def scrub(detail: str) -> str:
    """Nalo's error text goes into last_error and the log, so hide any phone number it might echo (#116)."""
    return re.sub(r"\d{9,}", "<number>", detail)


def send(phone: str, message: str, timeout: float = 30) -> str:
    """Send one text. Returns Nalo's job id; raises SmsError on any failure. Never logs the key or the number."""
    key = os.environ.get("NALO_SMS_API_KEY", "")
    if not key:
        raise SmsError("NALO_SMS_API_KEY is not set")
    body = json.dumps({
        "key": key,
        "msisdn": to_msisdn(phone),
        "message": message,
        "sender_id": os.environ.get("NALO_SMS_SENDER_ID", "WSB"),
    }).encode()
    req = urllib.request.Request(f"{NALO_URL}/send-message/", data=body,
                                 headers={"Content-Type": "application/json"}, method="POST")
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            data = json.loads(resp.read() or b"{}")
    except urllib.error.HTTPError as e:  # Nalo answered 4xx/5xx: its body says why (it never echoes the key)
        raise SmsError(scrub(f"Nalo HTTP {e.code}: {e.read()[:200].decode(errors='replace')}")) from None
    except (OSError, ValueError) as e:  # network down, timeout (URLError is OSError), a body that isn't JSON
        raise SmsError(f"Nalo unreachable: {type(e).__name__}: {e}") from None
    if str(data.get("status")) != "1701":
        raise SmsError(scrub(f"Nalo status {data.get('status')}: {data.get('message', '')}"))
    return str(data.get("job_id", ""))
