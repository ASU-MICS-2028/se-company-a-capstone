"""A real (non-health) queue to break the circularity of testing on our own simulation (issue #9).

Data: "Anonymous Bank" call-centre records, Israel, 1999 (Guedj and Mandelbaum, Technion SEE Center).
Every call with its queue entry, service start and end, and the agent. It is not clinic data:
a phone queue with about 8 agents and waits of seconds to minutes. We use it only to check that the
methods rank the same way on real arrivals and real service times.

Licence (from the data's documentation and the SEE Lab page): free for use; notify Prof. Avi Mandelbaum
or the SEE Research Team and acknowledge the source in any work that uses it. We do NOT commit the data:
it holds customer ids and agents' first names. This script downloads it into a folder outside the repo.

    python realdata.py fetch ~/twen-data/bank     # about 11 MB; needs bsdtar (macOS) or unrar
    TWEN_BANK_DIR=~/twen-data/bank python evaluate.py

How a call becomes a snapshot (same eight port features as the clinic):
- joins the line at q_start (or at vru_exit if an agent picked up at once: wait 0)
- position: calls in the queue at that moment, plus 1 (ASSUMPTION: ignores the bank's priority customers)
- arrived_ahead: same as position - 1 (every caller is "here")
- staff_on_duty: distinct agents who started a call in the 30 minutes before (ASSUMPTION: a proxy, the data
  has no rota)
- mean service, served and joined in the last hour: as for the clinic
- label: minutes from joining the line to an agent answering. Callers who hung up are counted in the line
  but have no label (their wait is censored)
Only the main queue's service types (PS, PE, NE, NW) are used; internet (IN) has its own agents.
"""

from __future__ import annotations

import hashlib
import shutil
import subprocess
import sys
import urllib.request
from datetime import UTC, datetime, timedelta
from pathlib import Path

import numpy as np

from port import FEATURE_ORDER
from snapshots import DEFAULT_MEAN_SERVICE_MINUTES, ROLLING_WINDOW

URL = "https://see-center.iem.technion.ac.il/databases/AnonymousBank/Data/AnonymousBank.rar"
SHA256 = "110527823a296e3163566f5d10d687e13859c60d963fd403d4623d89c7cadc4b"  # file fetched 15 Dec 2026
TYPES = {"PS", "PE", "NE", "NW"}
STAFF_WINDOW = 30.0  # minutes


def fetch(folder: Path) -> None:
    folder.mkdir(parents=True, exist_ok=True)
    rar = folder / "AnonymousBank.rar"
    if not rar.exists():
        urllib.request.urlretrieve(URL, rar)
    digest = hashlib.sha256(rar.read_bytes()).hexdigest()
    if digest != SHA256:
        raise SystemExit(f"checksum mismatch: {digest}")
    tool = shutil.which("bsdtar") or shutil.which("unrar")
    if tool is None:
        raise SystemExit("need bsdtar or unrar to open the .rar file")
    args = [tool, "-xf", str(rar)] if tool.endswith("bsdtar") else [tool, "x", "-o+", str(rar)]
    subprocess.run(args, cwd=folder, check=True)


def _minutes(hms: str) -> float:
    h, m, s = (int(p) for p in hms.split(":"))
    return 60 * h + m + s / 60


Call = tuple[float, float, float, float, float]


def read_calls(folder: Path) -> dict[str, list[Call]]:
    """Calls per day: (joined, left_queue, service_start, service_end, agent number), minutes after midnight.

    Service times and agent are nan for callers who hung up. Agents' names become numbers here.
    """
    agents: dict[str, int] = {}
    days: dict[str, list[Call]] = {}
    for path in sorted(folder.glob("*1999.txt")):
        for line in path.read_text(errors="replace").splitlines()[1:]:
            f = line.split("\t")
            if len(f) < 17 or f[4] not in TYPES:
                continue
            q_start, q_exit = _minutes(f[9]), _minutes(f[10])
            served = f[12] == "AGENT"
            s_start, s_end = _minutes(f[13]), _minutes(f[14])
            if int(f[11]) > 0:  # waited in the queue
                joined, left = q_start, q_exit
            elif served:  # answered at once
                joined = left = _minutes(f[7])
            else:
                continue  # hung up in the voice menu: never joined the line
            if left < joined or (served and (s_start < joined - 1 or s_end < s_start)):
                continue  # crosses midnight or inconsistent: drop
            agent = agents.setdefault(f[16], len(agents)) if served else np.nan
            days.setdefault(f[5], []).append(
                (joined, left, s_start if served else np.nan, s_end if served else np.nan, agent))
    return days


def day_arrays(date: str, calls: list[Call]) -> tuple[np.ndarray, np.ndarray]:
    """Snapshots (FEATURE_ORDER) and waits in minutes for the answered calls of one day."""
    c = np.array(sorted(calls))
    joined, left, s_start, s_end, agent = c.T
    served = ~np.isnan(s_start)
    ends = np.sort(s_end[served])
    by_end = np.argsort(s_end[served])
    lengths = (s_end - s_start)[served][by_end]
    day = datetime.strptime("19" + date, "%Y%m%d").replace(tzinfo=UTC)

    rows, waits = [], []
    for i in np.flatnonzero(served):
        t = joined[i]
        in_line = int(np.sum((joined < t) & (left > t)))
        done = int(np.searchsorted(ends, t, side="right"))
        recent = lengths[max(0, done - ROLLING_WINDOW):done]
        mean = float(recent.mean()) if recent.size else DEFAULT_MEAN_SERVICE_MINUTES
        working = served & (s_start >= t - STAFF_WINDOW) & (s_start <= t)
        staff = max(1, len(np.unique(agent[working])))
        rows.append([in_line + 1, in_line, staff, max(mean, 0.05),
                     done - np.searchsorted(ends, t - 60, side="right"),
                     np.searchsorted(joined, t, side="right") - np.searchsorted(joined, t - 60, side="right"),
                     t / 60, (day + timedelta(minutes=t)).weekday()])
        waits.append(max(0.0, s_start[i] - t))
    return np.array(rows, dtype=float).reshape(-1, len(FEATURE_ORDER)), np.array(waits)


if __name__ == "__main__":
    if len(sys.argv) != 3 or sys.argv[1] != "fetch":
        raise SystemExit("usage: python realdata.py fetch <folder outside the repo>")
    fetch(Path(sys.argv[2]).expanduser())
