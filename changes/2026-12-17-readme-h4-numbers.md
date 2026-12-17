---
title: README numbers after the burst runs
date: 2026-12-17
owner: Joseph Etse
contributors: none
issue: "#13"
pr: "#<PR number, once open>"
ai_used: yes
---

# README numbers after the burst runs

## What changed

The README now uses the numbers from PR #197: 37,399 taps (upper bound 8.01 × 10⁻⁵ per tap), 21,333 tickets, 141 clashes and 0 of 354 failing runs, and H4 at 73 of 73 runs with a lower bound of 0.951. The H4 paragraph says the burst runs replay only the probe's 15 failure runs, so H4 holds for these 15 outages. The alt text of figures 1 and 3 matches the redrawn figures. The alt text of the talk GIF still says 32,550, because that is what the GIF shows.

The per-tap bound is 1 − 0.05^(1/37,399) = 8.01 × 10⁻⁵. RESULTS.md and the paper print 8.00e-05 because `analyse.py` rounds the bound to 6 decimal places before it formats it.

## Why

Root files change only in PRs of their own, so this was kept out of #197.

## Who did what

| Person | Part |
|---|---|
| Joseph Etse | Asked for the update and reviews it |

## AI use

| Part of the change | Tool | What the AI did |
|---|---|---|
| README numbers and alt text | Claude Code | Replaced the old numbers with the ones in RESULTS.md and out/bounds.csv, and recomputed the per-tap bound |

## How to check it

Compare the RQ1 table and the H4 paragraph in `README.md` with the "all rounds" rows of `experiment/analysis/out/bounds.csv` and the H4 row of `experiment/analysis/RESULTS.md`.
