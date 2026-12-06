"""What the two gateway callbacks share (contract, tag `gateway`): the path secret, and keeping it out of the logs.

Africa's Talking can't sign its calls, so each callback URL carries a shared secret: `/gateway/{secret}/ussd` (#53)
and `/gateway/{secret}/sms-delivery` (#52). One secret, `TWEN_GATEWAY_SECRET`, serves both, because the contract
describes one `gatewaySecret` for both paths.
"""

import hmac
import logging
import os
import re

from app.queue import ApiError

SECRET_ENV = "TWEN_GATEWAY_SECRET"


def check_secret(given: str) -> None:
    """403 unless the path secret matches. With no secret configured, every call is refused, never accepted.

    `hmac.compare_digest` takes as long for a near miss as for a wild guess, so timing can't reveal the secret
    letter by letter. It is given bytes: on text it raises TypeError for any non-ASCII character, which would be a 500.
    The secret is read on every call, so a test (or an operator) can change it without a restart.
    """
    expected = os.environ.get(SECRET_ENV, "")
    if not expected or not hmac.compare_digest(given.encode(), expected.encode()):
        raise ApiError(403, "Forbidden")


SECRET_IN_PATH = re.compile(r"^/gateway/[^/?]+")


class HideGatewaySecret(logging.Filter):
    """Rewrite uvicorn's access log line so it shows `/gateway/{secret}/...`, never the secret itself.

    uvicorn logs each request as `'%s - "%s %s HTTP/%s" %d'` with five arguments, the third being the raw path
    (uvicorn 0.54, protocols/http). This changes that argument only, for every request under /gateway/, so a wrong
    secret, a 404 and a 405 are hidden too.
    """

    def filter(self, record: logging.LogRecord) -> bool:
        args = record.args
        if isinstance(args, tuple) and len(args) == 5 and isinstance(args[2], str):
            record.args = (*args[:2], SECRET_IN_PATH.sub("/gateway/{secret}", args[2]), *args[3:])
        return True


# Installed when the app is imported. uvicorn sets up its loggers before it imports the app, and a logging set-up
# replaces a logger's handlers but keeps its filters, so this stays in place (checked on a live server, plan #53).
logging.getLogger("uvicorn.access").addFilter(HideGatewaySecret())
