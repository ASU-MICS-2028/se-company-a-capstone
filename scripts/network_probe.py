"""Record what a clinic's mobile network does over a working day, for the offline board experiment (#92).

Every few seconds it sends one HTTPS request and appends a row to a CSV: the time, whether it worked, the HTTP
status and the round-trip time, or the error. Those rows become the "measured mobile conditions" fault in Toxiproxy.

Run it on a laptop tethered to a phone hotspot, one on MTN and one on Telecel, from 8:00 to 16:00:

    python3 scripts/network_probe.py https://<deployed api>/health --network mtn

Until the API is deployed, any small HTTPS page measures the same network, e.g.
https://www.google.com/generate_204. The CSV holds no phone numbers or names, only times and results.
Stop it with Ctrl+C. Python standard library only.
"""

import argparse
import csv
import time
import urllib.error
import urllib.parse
import urllib.request
from datetime import UTC, datetime
from pathlib import Path


def probe(url: str, timeout: float) -> tuple[bool, int | None, float | None, str]:
    """One request: (worked, HTTP status, round-trip ms, error). Any 2xx or 3xx counts as worked."""
    start = time.perf_counter()
    try:
        with urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": "twen-probe"}),
                                    timeout=timeout) as reply:
            reply.read()
            status = reply.status
    except urllib.error.HTTPError as exc:  # the network worked; the server said no
        status = exc.code
    except (urllib.error.URLError, TimeoutError, OSError) as exc:
        reason = getattr(exc, "reason", exc)
        return False, None, None, reason if isinstance(reason, str) else type(reason).__name__  # e.g. gaierror
    ms = round((time.perf_counter() - start) * 1000, 1)
    return status < 400, status, ms, ""


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("url")
    parser.add_argument("--network", required=True, help="mtn, telecel, ...: goes in the file name and each row")
    parser.add_argument("--every", type=float, default=10, help="seconds between requests (default 10)")
    parser.add_argument("--timeout", type=float, default=10, help="seconds before a request counts as failed")
    parser.add_argument("--out", type=Path, help="CSV path (default probe-<network>-<date>.csv)")
    args = parser.parse_args()
    url = urllib.parse.urlsplit(args.url)
    if url.scheme not in ("http", "https") or not url.netloc:
        parser.error(f"{args.url} is not a full URL; it should look like https://www.google.com/generate_204")
    out = args.out or Path(f"probe-{args.network}-{datetime.now(UTC):%Y-%m-%d}.csv")

    new = not out.exists()
    with out.open("a", newline="") as f:
        rows = csv.writer(f)
        if new:
            rows.writerow(["at_utc", "network", "ok", "status", "rtt_ms", "error"])
        print(f"Writing to {out}. Ctrl+C to stop.")
        while True:
            started = time.monotonic()
            at = datetime.now(UTC).isoformat(timespec="seconds")
            ok, status, ms, error = probe(args.url, args.timeout)
            rows.writerow([at, args.network, int(ok), status or "", ms if ms is not None else "", error])
            f.flush()  # a dead battery loses one row, not the day
            print(at, "ok" if ok else "FAIL", ms if ok else error)
            time.sleep(max(0.0, args.every - (time.monotonic() - started)))


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        pass
