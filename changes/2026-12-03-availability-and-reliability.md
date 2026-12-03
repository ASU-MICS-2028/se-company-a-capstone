---
title: Availability and reliability calculated, with a load test and restart times measured
date: 2026-12-03
owner: Joseph Etse
contributors: none
issue: "#12"
pr: "#88"
ai_used: yes
---

# Availability and reliability calculated, with a load test and restart times measured

## What changed

- `docs/quality/availability-and-reliability.md`: availability for every component from MTBF and MTTR, each patient channel in series, the staff board with the offline PWA in parallel, and reliability over a clinic day and a month. Each input is marked sourced, assumed or measured.
- `docs/quality/availability.py`: computes every table, with asserts that check the formulas and the proposal's earlier figures. Standard library only.
- `docs/quality/locustfile.py`: the load test for web join and call-next.
- Plan 12: three `Done when` boxes ticked, and a log line.

Headline: the staff board goes from 0.966 (cloud only) to 0.9989 with the offline PWA on the demo host. The worst case, where power cuts take down both paths at once, is 0.9795. Measured: 2,501 of 2,501 requests succeeded in a 60 s load test (95th percentile 66 ms), and an API or database restart recovers in under 0.6 s.

## Why

Issue #12 and the brief's quality-engineering theme ask for availability and reliability calculations with sourced assumptions and at least one measured figure. The lecturer researches this area, so expect it at Q&A.

## Who did what

| Person | Part |
|---|---|
| Joseph Etse | Owner of #12; chose the components, the definition of "available" and the assumptions to defend |

## AI use

| Part of the change | Tool | What the AI did | What a person checked or changed |
|---|---|---|---|
| Calculation, script and doc | Claude Code | Wrote `availability.py` and the doc. Pulled Africa's Talking's monthly uptime from its status page, and the DigitalOcean and Oracle SLA terms, by web search. Picked the assumed MTBF and MTTR values and marked each one as assumed. | Joseph skimmed the draft; the changes on 3 Dec follow his answers |
| Load test and restart timing | Claude Code | Wrote `locustfile.py`. Ran it against PR #81's backend on a laptop with PostgreSQL 16, timed five API and five database restarts, and found that a join answers 500 while the database is down | Joseph skimmed the draft; the changes on 3 Dec follow his answers |

## How to check it

- `python3 docs/quality/availability.py`: the asserts pass, and the printed tables match the doc.
- Repeat the measurements with the commands in the doc, under "How to repeat both".
- `python3 scripts/index.py --check` and `python3 -m unittest discover -s tests` pass.
