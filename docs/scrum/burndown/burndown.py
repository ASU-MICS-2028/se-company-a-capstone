"""Draw the sprint burndown charts as SVG files next to this script.

Run: python3 docs/scrum/burndown/burndown.py
Standard library only (matplotlib isn't installed on the machine that made these).
The method and the evidence for every date are in README.md in this folder.
"""
from datetime import date, timedelta
from pathlib import Path

HERE = Path(__file__).resolve().parent

# Each sprint: first day, last day, last day with data, the unit, and the work items.
# An item is (size, date it was finished or None). Dates are UTC, which is Ghana time.
SPRINTS = {
    "sprint-1": dict(
        title="Sprint 1 (16–22 Nov): work items closed",
        unit="items (merged PRs + closed issues; no point estimates)",
        start=date(2026, 11, 16), end=date(2026, 11, 22), today=date(2026, 11, 22),
        # PRs #23 #24 #25 #26 #27 #28 merged on 18 Nov. No issue closed 16–22 Nov.
        items=[(1, date(2026, 11, 18))] * 6,
    ),
    "sprint-2": dict(
        title="Sprint 2 (23–29 Nov): story points remaining",
        unit="points (41 committed)",
        start=date(2026, 11, 23), end=date(2026, 11, 29), today=date(2026, 11, 30),
        items=[
            (3, date(2026, 11, 23)),  # 1  findings.md, PR #37
            (3, None),                # 2  personas and journey map (#6)
            (5, None),                # 3  8+ user stories (#5)
            (2, date(2026, 11, 30)),  # 4  architecture decisions, PR #57 (02:01)
            (5, date(2026, 11, 24)),  # 5  openapi.yaml v0.1, PR #43
            (3, date(2026, 11, 30)),  # 6  backend scaffold, PR #65 (02:01)
            (3, None),                # 7  generator: merged in PR #71, but no sample CSV
            (5, None),                # 8  baselines and MAE: PR #72 still open
            (3, date(2026, 11, 27)),  # 9  frontend scaffold, PR #63
            (2, date(2026, 11, 23)),  # 10 CI, PR #41
            (2, date(2026, 11, 23)),  # 11 risk register, PR #42
            (3, None),                # 12 paper outline and 10 sources (#13)
            (1, None),                # 13 cadence decision, #3 closed
            (1, date(2026, 11, 23)),  # 14 grade and feedback posted on #1, #1 closed
        ],
    ),
    "sprint-3": dict(
        title="Sprint 3 (30 Nov–6 Dec): story points remaining",
        unit="points (83 committed, estimated on 3 Dec)",
        start=date(2026, 11, 30), end=date(2026, 12, 6), today=date(2026, 12, 6),
        # Sizes match sprint-3-backlog.md.
        items=[
            (3, date(2026, 12, 6)),  # 1 data model, PR #62
            (5, date(2026, 12, 6)),  # 2 tickets, queue, state machine, PR #70
            (2, date(2026, 12, 6)),  # 3 contract v0.2.1, PR #80
            (5, date(2026, 12, 6)),  # 4 merge after an outage (backend), PR #95
            (3, date(2026, 12, 6)),  # 5 web join and ticket status, PR #81
            (3, date(2026, 12, 6)),  # 6 predictor port, PR #82
        ]
        + [(5, None)]  # 7 outbox and SMS, not started
        + [(5, date(2026, 12, 6))]  # 8 USSD, PR #105
        + [(8, date(2026, 12, 6))]  # 9 diagrams, PR #106
        + [(5, date(2026, 12, 5))]  # 10 naive and M/M/c baselines, PR #72
        + [(1, None)]  # 11 sample CSV
        + [
            (2, date(2026, 12, 6)),  # 12 offline board plan, PR #77
            (3, date(2026, 12, 6)),  # 13 offline board step 1, PR #78
            (3, date(2026, 12, 6)),  # 14 offline board step 2, PR #83
            (3, date(2026, 12, 6)),  # 15 offline board step 3, PR #84
        ]
        + [(5, date(2026, 12, 6))]  # 16 requirements matrix, PR #86
        + [(5, date(2026, 12, 6))]  # 17 personas (#99) and low-fi wireframes (#100)
        + [(3, None)]  # 18 hi-fi wireframes
        + [(2, date(2026, 12, 6))]  # 19 research question, PR #79
        + [
            (5, date(2026, 12, 4)),  # 20 test plan, PR #90
            (5, date(2026, 12, 4)),  # 21 availability and reliability, PR #88
            (2, date(2026, 12, 4)),  # 22 Scrum records, PR #87
        ],
    ),
    "sprint-4": dict(
        title="Sprint 4 (7–10 Dec): story points remaining",
        unit="points (38 committed, planned on 5 Dec)",
        start=date(2026, 12, 7), end=date(2026, 12, 10), today=date(2026, 12, 10),
        # Sizes match sprint-4-backlog.md. Items merged on 6 Dec, before the sprint
        # began, count from the end of Mon 7 (the first point after "start").
        items=[
            (1, date(2026, 12, 6)),  # 1  backend chain #62 #70 #80 #81 #82
            (1, date(2026, 12, 6)),  # 2  offline board stack #77 #78 #83 #84
            (1, date(2026, 12, 6)),  # 3  requirements, PR #86 with Liza's review
            (1, None),               # 4  research question: #79 merged, no approval from Micheal on record
            (5, date(2026, 12, 6)),  # 5  board on the real backend, PR #97, #18 closed by #103
            (5, date(2026, 12, 6)),  # 6  backend offline rules, PR #95
            (5, None),               # 7  USSD: menu in #105, but no simulator session
            (5, date(2026, 12, 9)),  # 8  outbox, worker and SMS, PR #110 (18:22)
            (5, date(2026, 12, 6)),  # 9  diagrams, PR #106
            (5, None),               # 10 wireframes from the built screens (#6 open)
            (3, None),               # 11 usability test (#30 open)
            (1, None),               # 12 demo script #109 merged; rehearsal not on record
        ],
    ),
    "sprint-5": dict(
        title="Sprint 5 (11–18 Dec): story points remaining",
        unit="points (47 committed, estimated on 15 Dec)",
        start=date(2026, 12, 11), end=date(2026, 12, 18), today=date(2026, 12, 17),
        # Sizes match sprint-5-backlog.md. Add each merge date as it lands.
        items=[
            (1, date(2026, 12, 11)),  # 1  place in line, PR #122
            (1, date(2026, 12, 13)),  # 2  request timeout, PR #126
            (3, date(2026, 12, 13)),  # 3  experiment round 1, PR #125
            (1, date(2026, 12, 13)),  # 4  same tickets tapped, PR #127
            (2, date(2026, 12, 13)),  # 5  experiment round 2, PR #128
            (2, date(2026, 12, 16)),  # 6  experiment round 3, PR #135
            (3, date(2026, 12, 15)),  # 7  experiment analysis, PR #129
            (5, date(2026, 12, 15)),  # 8  wait-time model, PR #130
            (3, date(2026, 12, 14)),  # 9  deploy files and runbook, PR #117
            (2, date(2026, 12, 16)),  # 10 live on the VM, #113 box ticked 16 Dec (PR #156)
            (3, date(2026, 12, 14)),  # 11 shared USSD code route, PR #123
            (2, date(2026, 12, 17)),  # 12 a real dial on *920*260#, B-001 at 00:07 (#120)
            (8, None),                # 13 paper (#13)
            (5, None),                # 14 ASERC talk (#16)
            (3, date(2026, 12, 17)),  # 15 ethics and AI use, PR #161 (00:47), #14 closed
            (2, date(2026, 12, 15)),  # 16 Scrum records, PR #131 (07:37)
            (1, date(2026, 12, 15)),  # 17 stale issues #2 #3 #11 #17 closed (07:20)
        ],
    ),
}


def remaining(items, start, end, today):
    """Remaining size at the start, then at the end of each day up to min(end + 1, today)."""
    total = sum(s for s, _ in items)
    days, out, d = [], [total], start
    while d <= today and d <= end + timedelta(days=1):
        days.append(d)
        out.append(total - sum(s for s, done in items if done and done <= d))
        d += timedelta(days=1)
    return total, days, out


def svg(name, s):
    total, days, actual = remaining(s["items"], s["start"], s["end"], s["today"])
    n = (s["end"] - s["start"]).days + 1          # sprint days; ideal hits 0 at x = n
    slots = n + 1 + (1 if days and days[-1] > s["end"] else 0)
    W, H, L, R, T, B = 720, 400, 60, 20, 72, 70
    x = lambda i: round(L + i * (W - L - R) / (slots - 1), 1)
    y = lambda v: round(T + (1 - v / total) * (H - T - B), 1)
    labels = ["start"] + [(s["start"] + timedelta(days=i)).strftime("%a %d")
                          for i in range(slots - 1)]
    out = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" '
           f'font-family="sans-serif" font-size="12">',
           f'<rect width="{W}" height="{H}" fill="white"/>',
           f'<text x="{L}" y="24" font-size="16" font-weight="bold">{s["title"]}</text>',
           f'<text x="{L}" y="42" fill="#555">Remaining {s["unit"]}</text>']
    for v in sorted({0, total // 2, total}):
        out.append(f'<line x1="{L}" x2="{W - R}" y1="{y(v)}" y2="{y(v)}" stroke="#ddd"/>'
                   f'<text x="{L - 8}" y="{y(v) + 4}" text-anchor="end">{v}</text>')
    for i, lab in enumerate(labels):
        if lab:
            out.append(f'<text x="{x(i)}" y="{H - B + 18}" text-anchor="middle">{lab}</text>')
    if slots > n + 1:
        out.append(f'<line x1="{x(n)}" x2="{x(n)}" y1="{T}" y2="{H - B}" stroke="#999" '
                   f'stroke-dasharray="2 3"/><text x="{x(n) + 4}" y="{T + 12}" fill="#555">'
                   f'sprint end</text>')
    out.append(f'<line x1="{x(0)}" y1="{y(total)}" x2="{x(n)}" y2="{y(0)}" '
               f'stroke="#888" stroke-dasharray="6 4" stroke-width="2"/>')
    pts = " ".join(f"{x(i)},{y(v)}" for i, v in enumerate(actual))
    out.append(f'<polyline points="{pts}" fill="none" stroke="#c0392b" stroke-width="3"/>')
    for i, v in enumerate(actual):
        out.append(f'<circle cx="{x(i)}" cy="{y(v)}" r="4" fill="#c0392b"/>'
                   f'<text x="{x(i)}" y="{y(v) - 9}" text-anchor="middle">{v}</text>')
    ly = H - 22
    out.append(f'<line x1="{L}" x2="{L + 30}" y1="{ly}" y2="{ly}" stroke="#888" '
               f'stroke-dasharray="6 4" stroke-width="2"/><text x="{L + 36}" y="{ly + 4}">ideal</text>'
               f'<line x1="{L + 100}" x2="{L + 130}" y1="{ly}" y2="{ly}" stroke="#c0392b" '
               f'stroke-width="3"/><text x="{L + 136}" y="{ly + 4}">actual (end of day)</text></svg>')
    (HERE / f"{name}.svg").write_text("\n".join(out) + "\n", encoding="utf-8")
    return actual


if __name__ == "__main__":
    a1, a2, a3, a4, a5 = (svg(k, v) for k, v in SPRINTS.items())
    assert a1 == [6, 6, 6, 0, 0, 0, 0, 0], a1
    assert a2 == [41, 33, 28, 28, 28, 25, 25, 25, 20], a2   # 21 of 41 points done
    assert a3 == [83, 83, 83, 83, 83, 71, 66, 9], a3  # 74 of 83 points done by 6 Dec
    assert a4 == [38, 20, 20, 15, 15], a4           # 23 of 38 points done by 10 Dec
    assert a5 == [47, 46, 46, 39, 33, 22, 18, 13], a5  # 34 of 47 points done by 17 Dec
    print("wrote", ", ".join(f"{k}.svg" for k in SPRINTS))
