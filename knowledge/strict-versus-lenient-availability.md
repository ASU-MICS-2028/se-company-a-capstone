---
title: Strict versus lenient availability
tags: [quality, availability, calculation]
source: "Lecture 17"
---

# Strict versus lenient availability

A system is not only "up" or "down". It can be **degraded**: reachable but slow or partly broken. How you count degraded time changes the answer.

Class example, a bus ticketing site in the December rush, observed for 60 minutes:

- 40 minutes fully working, 15 minutes degraded, 5 minutes fully down.
- **Strict** (only fully working time counts): 40 / 60 ≈ 66.7%.
- **Lenient** (degraded time counts as up): 55 / 60 ≈ 91.7%.

The lesson: an SLA must say which method it uses. A lenient figure presented without explanation is not meticulous, and a provider's advertised availability can look better than what users experience for exactly this reason.

## Use it in the capstone

Say in the availability study and paper how we count the board's offline time: the board is degraded (no texts, no cloud sync) but staff keep working. State whether 0.9989 treats that as up.

## Related

- [Availability from uptime, MTBF and MTTR](availability-from-uptime-mtbf-and-mttr.md)
- [Quality attribute scenarios](quality-attribute-scenarios.md)
