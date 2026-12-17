"""Tables for the README from results/run/*.csv (run.mjs) and results/ramp.csv (ramp.mjs). Standard library only.
    python3 experiment/simulated-users/summarise.py      -> results/summary.md
"""
import csv
from collections import defaultdict
from pathlib import Path

HERE = Path(__file__).parent / "results"


def rows(name):
    with open(HERE / name, newline="") as f:
        return list(csv.DictReader(f))


def pct(xs, q):
    xs = sorted(xs)
    return xs[min(len(xs) - 1, max(0, -(-int(q * 100) * len(xs) // 100) - 1))] if xs else None


def table(head, body):
    out = ["| " + " | ".join(head) + " |", "|" + "---|" * len(head)]
    out += ["| " + " | ".join(str(c) for c in r) + " |" for r in body]
    return "\n".join(out)


def sec(ms):
    return f"{int(ms) / 1000:.1f} s" if ms is not None else ""


def section(folder, title):
    tasks, reqs, lay = rows(f"{folder}/tasks.csv"), rows(f"{folder}/requests.csv"), rows(f"{folder}/layout.csv")
    md = []

    # Task completion per task and kind of persona.
    by = defaultdict(list)
    for t in tasks:
        by[(t["task"], t["archetype"])].append(t)
    body = []
    for (task, arch), ts in sorted(by.items()):
        ok = [t for t in ts if t["ok"] == "1"]
        ms = [int(t["ms"]) for t in ok if int(t["ms"]) > 0]
        steps = [int(t["steps"]) for t in ok]
        body.append([task, arch, f"{len(ok)} of {len(ts)}", sec(pct(ms, 0.5)), sec(max(ms) if ms else None),
                     pct(steps, 0.5) if steps else ""])
    md += [f"## {title}", "", "### Tasks", table(["Task", "Persona", "Completed", "Median time", "Slowest", "Median steps"], body)]

    fails = [t for t in tasks if t["ok"] != "1"]
    md += ["", "Failed tasks:", ""] + ([f"- {t['persona']} ({t['archetype']}): {t['task']}. {t['note']}" for t in fails] or ["- none"])
    notes = defaultdict(int)
    for t in tasks:
        for n in filter(None, (x.strip() for x in t["note"].split(";"))):
            if "shown" in n or "told" in n or "160" in n:
                notes[f"{t['task']}: {n}"] += 1
    md += ["", "Wrong input, and whether the app said what was wrong:", ""] + [f"- {k}: {v}" for k, v in sorted(notes.items())]

    # Request latency by endpoint, unthrottled only (throttled pages add the 400 ms the script put there).
    lat = defaultdict(list)
    status = defaultdict(lambda: defaultdict(int))
    for r in reqs:
        key = r["endpoint"]
        status[key][r["status"]] += 1
        if r["throttled"] == "0" and r["ms"] and r["status"].startswith("2"):
            lat[key].append(int(r["ms"]))
    body = []
    for key in sorted(status):
        ms = lat.get(key, [])
        n = sum(status[key].values())
        bad = sum(v for s, v in status[key].items() if not s.startswith("2"))
        body.append([key, n, bad, " ".join(f"{s}:{v}" for s, v in sorted(status[key].items())),
                     pct(ms, 0.5) if ms else "", pct(ms, 0.95) if ms else "", max(ms) if ms else ""])
    md += ["", "### Requests during the run (unthrottled latency, ms)",
           table(["Endpoint", "Requests", "Not 2xx", "Statuses", "p50", "p95", "Max"], body)]

    # Layout: sideways scrolling and small targets, per page and width.
    lw = defaultdict(lambda: [0, 0, set()])
    for r in lay:
        k = (r["page"], int(r["width"]))
        lw[k][0] += 1
        lw[k][1] += int(r["overflowPx"]) > 0
        lw[k][2].update(filter(None, r["smallTargets"].split(" | ")))
    md += ["", "### Layout checks", table(["Page", "Width (CSS px)", "Checks", "Scrolls sideways", "Targets under 24 px"],
                                         [[p, w, n, o, ", ".join(sorted(s)) or "none"] for (p, w), (n, o, s) in sorted(lw.items())])]
    return md


md = section("run", "All 100 personas on main") + [""]
if (HERE / "rerun-on-pr166").exists():
    md += section("rerun-on-pr166", "The 13 low-vision and small-phone personas again, on PR #166's build") + [""]

if (HERE / "ramp.csv").exists():
    r = rows("ramp.csv")
    md += ["", "## Ramp (all at once, no browsers)", table(list(r[0].keys()), [list(x.values()) for x in r])]
if (HERE / "limits.csv").exists():
    r = rows("limits.csv")
    md += ["", "## Default rate limits", table(list(r[0].keys()), [list(x.values()) for x in r])]

(HERE / "summary.md").write_text("# Simulated users: summary tables\n\nSimulated users (scripted personas), not real "
                                 "participants. Made by summarise.py; do not edit by hand.\n\n" + "\n".join(md) + "\n")
print((HERE / "summary.md").read_text())
