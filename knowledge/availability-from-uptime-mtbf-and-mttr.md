---
title: Availability from uptime, MTBF and MTTR
tags: [quality, availability, calculation]
source: "Lecture 17; Lecture 18"
---

# Availability from uptime, MTBF and MTTR

**Availability** is the share of time a system is up:

- A = total uptime / (total uptime + total downtime)
- or A = MTBF / (MTBF + MTTR)

where **MTBF** is mean time *between* failures (the course's definition) and **MTTR** is mean time to repair (or recover; say which). Convert all times to the same unit (minutes) first, and don't round until the final answer.

Example: 3 hours observed, 30 minutes down: 150 / 180 ≈ 83.3%.

Related metrics: **MTTF** (mean time to failure, used for non-repairable parts), **MTTD** (mean time to detect), **MTTA** (mean time to acknowledge). Service terms: an **SLI** is the measured indicator, an **SLO** is the target for it, an **SLA** is the contract that promises it.

**The nines** (downtime per year): 99.9% ≈ 8 h 45 min; 99.99% ≈ 52 min 34 s, the lecturer's recommended target.

## Use it in the capstone

Our availability study (`docs/quality/availability-and-reliability.md`) uses these formulas; the board's 0.9989 means about 49 minutes down a month. Expect this calculation in the final interview.

## Related

- [Reading MTBF and MTTR from a failure timeline](reading-mtbf-and-mttr-from-a-failure-timeline.md)
- [Strict versus lenient availability](strict-versus-lenient-availability.md)
- [Series and parallel availability](series-and-parallel-availability.md)
