---
title: Pilot budget for one district hospital OPD, with a 10-clinic scale-up
date: 2026-12-03
owner: Joseph Etse
contributors: none
issue: "none (the lecturer asked for a budget; no issue owns it)"
pr: "#89"
ai_used: yes
---

# Pilot budget for one district hospital OPD, with a 10-clinic scale-up

## What changed

New file `docs/quality/budget.md`: a 12-month pilot budget for one OPD, in GHS and USD. It covers hosting, the database, SMS, USSD sessions and the code fees, a laptop and UPS for the offline board, training, support and maintenance time, and contingency. It shows the volume assumptions, marks every figure as sourced, assumed or derived, and adds a line for 10 clinics.

Total: about GHS 87,700 (USD 7,300) a year, or GHS 2.25 per patient visit. For 10 clinics: about GHS 336,500 (USD 28,000).

## Why

The lecturer asked for "a budget, in case the idea gets implemented". It also costs the paid host that the availability calculation (#12) uses for its pilot figures.

## Who did what

| Person | Part |
|---|---|
| Joseph Etse | Owner; chose to cost the pilot design we are building |

## AI use

| Part of the change | Tool | What the AI did | What a person checked or changed |
|---|---|---|---|
| Budget and sources | Claude Code | Found the prices by web search (Africa's Talking rates through third-party pages, because its own pricing page refused automated reads; DigitalOcean; Jumia and Aedkit; cedi rate). Set the volume and salary assumptions, did the arithmetic, and marked each figure | Joseph skimmed the draft; the changes on 3 Dec follow his answers |

## How to check it

- Re-add the lines in the table: the subtotal is GHS 76,251, plus 15 % gives GHS 87,689.
- Open each source link and compare the price and date.
- `python3 scripts/index.py --check` and `python3 -m unittest discover -s tests` pass.
