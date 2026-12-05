"""Availability and reliability of Twɛn (#12). Prints the tables in docs/quality/availability-and-reliability.md.

    python3 docs/quality/availability.py

Standard library only. Every figure's source is in the doc's "Component figures" table; change a number here and
re-run, and the doc's tables are regenerated from the output. The asserts at the bottom check the formulas.

A = MTBF / (MTBF + MTTR). Series: multiply. Parallel: 1 - product of (1 - A). R(t) = exp(-t / MTBF).
Hours throughout. A month is 730 h (8760 / 12).
"""

import math

MONTH = 730.0
CLINIC_DAY = 8.0

# Africa's Talking status page, monthly uptime per component, Jan-Nov 2026 (status.africastalking.com/uptime,
# read 3 Dec 2026). Months at 1.0 had no recorded incident.
AT_SMS_2026 = [1.0, 0.99843, 1.0, 0.99952, 1.0, 0.997922, 1.0, 0.9998646, 0.9998326, 1.0, 1.0]
AT_USSD_2026 = [1.0, 0.98587, 1.0, 0.999758, 1.0, 0.995008, 1.0, 1.0, 0.999665, 1.0, 1.0]


def from_monthly_uptime(months: list[float]) -> tuple[float, float]:
    """(MTBF, MTTR) from monthly uptime, counting each month with downtime as one failure.

    ponytail: one failure per bad month undercounts failures, so MTBF is an upper bound and MTTR a
    lower one; A itself is exact. Use the incident list instead if a paper reviewer asks.
    """
    hours = len(months) * MONTH
    down = sum((1 - m) * MONTH for m in months)
    failures = sum(1 for m in months if m < 1)
    return (hours - down) / failures, down / failures


SMS_MTBF, SMS_MTTR = from_monthly_uptime(AT_SMS_2026)
USSD_MTBF, USSD_MTTR = from_monthly_uptime(AT_USSD_2026)

# name: (MTBF h, MTTR h). Sources and S/A/M (sourced, assumed, measured) are in the doc.
C = {
    "web_app": (2190, 0.5),            # A: a bad static build about once a quarter, rolled back in 30 min
    "api": (720, 0.1),                 # A: one crash or hang a month; M: restart 0.42 s, 6 min allows for detection
    "postgres": (4380, 0.5),           # A: twice a year (disk, memory, upgrade); M: restart 0.44 s
    "worker": (720, 0.1),              # A: same process type and restart policy as the API
    "sms_gateway": (SMS_MTBF, SMS_MTTR),     # S: Africa's Talking status page, 2026
    "ussd_gateway": (USSD_MTBF, USSD_MTTR),  # S: Africa's Talking status page, 2026
    "mobile_network": (720, 3.6),      # A: 99.5 %, one 3.6 h problem a month on the patient's network
    "clinic_connectivity": (168, 4.0),  # S: F11, weekly outages (MTBF); A: 4 h to restore (MTTR)
    "demo_host": (720, 7.3),           # A: Oracle Always Free has no SLA; 99 % assumed
    "pilot_host": (8760, 0.876),       # S: DigitalOcean Droplet SLA 99.99 % a month
    "staff_laptop": (4380, 2.0),       # A: a freeze or failed update twice a year, 2 h to fix
    "local_power": (168, 3.43),        # A: same weekly cuts; laptop battery + UPS leave 98 % (proposal §6)
}


def avail(mtbf: float, mttr: float) -> float:
    return mtbf / (mtbf + mttr)


def series(*names: str) -> float:
    return math.prod(avail(*C[n]) for n in names)


def parallel(*a: float) -> float:
    return 1 - math.prod(1 - x for x in a)


def series_mtbf(*names: str) -> float:
    """A chain fails when any part fails, so failure rates add."""
    return 1 / sum(1 / C[n][0] for n in names)


def reliability(mtbf: float, t: float) -> float:
    return math.exp(-t / mtbf)


def downtime_per_month(a: float) -> str:
    h = (1 - a) * MONTH
    return f"{h:.1f} h" if h >= 1 else f"{h * 60:.0f} min"


def paths(host: str) -> dict[str, tuple[str, ...]]:
    core = (host, "api", "postgres")
    text = (host, "postgres", "worker", "sms_gateway", "mobile_network")
    return {
        "USSD join": ("mobile_network", "ussd_gateway", *core),
        "Web join": ("mobile_network", "web_app", *core),
        '"Come now" SMS': text,
        "USSD join + text": tuple(dict.fromkeys(("mobile_network", "ussd_gateway", *core, *text))),
        "Web join + text": tuple(dict.fromkeys(("mobile_network", "web_app", *core, *text))),
        "Staff board, cloud only": ("staff_laptop", "clinic_connectivity", "web_app", *core),
    }


def board(host: str) -> dict[str, float]:
    cloud_part = series("clinic_connectivity", "web_app", host, "api", "postgres")
    local_part = series("local_power")
    laptop = series("staff_laptop")
    return {
        "cloud only": laptop * cloud_part,
        "offline PWA, naive parallel": parallel(laptop * cloud_part, laptop * local_part),
        "offline PWA, shared laptop": laptop * parallel(cloud_part, local_part),
        # Worst case: every local failure (a cut longer than battery + UPS) happens inside a clinic outage,
        # so the cloud path is down too and the pair is only as good as its better path.
        "offline PWA, outages fully correlated": laptop * max(cloud_part, local_part),
    }


def report() -> None:
    print("## Components\n")
    print("| Component | MTBF (h) | MTTR (h) | A | Down per month |")
    print("|---|---:|---:|---:|---:|")
    for n, (f, r) in C.items():
        a = avail(f, r)
        print(f"| {n} | {f:,.0f} | {r:.2f} | {a:.5f} | {downtime_per_month(a)} |")
    for host in ("demo_host", "pilot_host"):
        print(f"\n## Paths on {host}\n")
        print("| Path | A | Down per month | System MTBF (h) | R(8 h day) | R(month) |")
        print("|---|---:|---:|---:|---:|---:|")
        for name, parts in paths(host).items():
            a, m = series(*parts), series_mtbf(*parts)
            print(f"| {name} | {a:.4f} | {downtime_per_month(a)} | {m:,.0f} | "
                  f"{reliability(m, CLINIC_DAY):.4f} | {reliability(m, MONTH):.4f} |")
        print("\n| Staff board | A | Down per month |")
        print("|---|---:|---:|")
        for name, a in board(host).items():
            print(f"| {name} | {a:.4f} | {downtime_per_month(a)} |")


def self_check() -> None:
    assert abs(avail(99, 1) - 0.99) < 1e-12
    assert abs(parallel(0.9, 0.9) - 0.99) < 1e-12
    assert abs(reliability(100, 100) - math.exp(-1)) < 1e-12
    # Proposal §6 figures, from its own inputs: 0.97 x 0.995 x 0.999 and 1 - (1 - 0.964)(1 - 0.970)
    assert round(0.97 * 0.995 * 0.999, 3) == 0.964
    assert round(parallel(0.964, 0.970), 4) == 0.9989
    # Status-page conversion keeps A exact
    for months, (f, r) in ((AT_SMS_2026, (SMS_MTBF, SMS_MTTR)), (AT_USSD_2026, (USSD_MTBF, USSD_MTTR))):
        assert abs(avail(f, r) - sum(months) / len(months)) < 1e-9
    # A chain is never better than its weakest part; a parallel pair never worse than its best
    for host in ("demo_host", "pilot_host"):
        for parts in paths(host).values():
            assert series(*parts) <= min(avail(*C[n]) for n in parts)
        b = board(host)
        assert (b["cloud only"] < b["offline PWA, outages fully correlated"]
                < b["offline PWA, shared laptop"] <= b["offline PWA, naive parallel"])
    # The pilot host is better than the demo host on every path
    for name in paths("demo_host"):
        assert series(*paths("pilot_host")[name]) > series(*paths("demo_host")[name])


if __name__ == "__main__":
    self_check()
    report()
