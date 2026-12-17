"""Rate limits for the two public patient endpoints (#59).

The numbers come from the environment, so tuning them is not a contract change. The per-phone limit is the strict
one. Per address is loose on purpose: mobile networks put many patients behind one address, and behind the demo
host's Caddy every request arrives from Caddy unless uvicorn trusts its forwarded header (see backend/README.md).
"""

import hashlib
import os
import threading
import time


class Window:
    """At most `limit` hits per key in each fixed window of `seconds`.

    ponytail: kept in this process's memory, so it assumes one API process (true for the demo's Compose file).
    Several processes would each count on their own; then move the counts into PostgreSQL.
    """

    def __init__(self, limit: int, seconds: int):
        self.limit, self.seconds = limit, seconds
        self.hits: dict[str, tuple[int, int]] = {}  # key -> (window number, hits in it)
        self.lock = threading.Lock()  # sync endpoints run in a thread pool

    def wait(self, key: str) -> int:
        """Count a hit and return 0, or, if the key is over its limit, the seconds until the next window."""
        now = time.time()
        window = int(now // self.seconds)
        with self.lock:
            if len(self.hits) > 50_000:  # forget earlier windows now and then, so memory stays small
                self.hits = {k: v for k, v in self.hits.items() if v[0] == window}
            seen, count = self.hits.get(key, (window, 0))
            if seen != window:
                count = 0
            if count >= self.limit:
                return int((window + 1) * self.seconds - now) + 1
            self.hits[key] = (window, count + 1)
            return 0

    def give_back(self, key: str) -> None:
        """Take back one hit for a try that failed on our side, such as a database outage."""
        with self.lock:
            window, count = self.hits.get(key, (0, 0))
            if count:
                self.hits[key] = (window, count - 1)

    def clear(self) -> None:
        with self.lock:
            self.hits.clear()


def number(name: str, default: int) -> int:
    return int(os.environ.get(name, str(default)))


# Per address, two windows. The hour is as high as the clinic's whole web day (TWEN_WEB_TICKETS_PER_DAY, 300), so a
# busy clinic behind one shared address (clinic Wi-Fi, a carrier's NAT) is never refused for sharing it: an
# Obuasi-sized OPD has about 475 tickets a day across every channel. The minute stops a script that floods the page:
# 30 a minute is still far above any real clinic's arrivals, and a flood of 300 takes at least 10 minutes.
JOINS_PER_ADDRESS = Window(number("TWEN_WEB_JOINS_PER_ADDRESS_PER_HOUR", 300), 3600)
JOINS_PER_ADDRESS_BURST = Window(number("TWEN_WEB_JOINS_PER_ADDRESS_PER_MINUTE", 30), 60)
JOINS_PER_PHONE = Window(number("TWEN_WEB_JOINS_PER_PHONE_PER_HOUR", 5), 3600)
READS_PER_ADDRESS = Window(number("TWEN_WEB_READS_PER_ADDRESS_PER_MINUTE", 120), 60)


def phone_key(phone: str) -> str:
    """The per-phone counter is keyed by a hash, so the numbers themselves never sit in memory."""
    return hashlib.sha256(phone.encode()).hexdigest()
