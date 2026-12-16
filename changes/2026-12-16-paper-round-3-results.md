---
title: Paper updated with the round 3 experiment results
date: 2026-12-16
owner: Joseph Etse
contributors: none
issue: "#13"
pr: "#TBD"
ai_used: yes
---

# Paper updated with the round 3 experiment results

## What changed

- `paper/main.tex`: the round 3 numbers from `experiment/results-v3/README.md` replace the blue "confirm round 3" text. The paper now covers:
  - core runs 6 to 10, special scenarios S1 to S8 (with a new table), the S3 fix and rerun, S8 hold timing, S9 real-time outages and the online-only board;
  - X2, and the A1, A2 and A4 runs that let each rule fail. The H3 verdict now reads: A2, A3 and A4 each fail on their own, and A1 fails only together with A2;
  - new deviations and threats: S3 and S4 move only the board's clock, S9 tap spacing, the online-only build does not simulate redoing a tap, oracle checks 1, 2 and 4, and the S7 server error at the cloud's 901st ticket;
  - texts now go through the shared class gateway.
- Still marked `\todo`: totals and bounds over all three rounds, H4 and the measured cells, and the network probe numbers. They wait for the analysis rerun.
- `paper/CHECKLIST.md`: a new round 3 section, one row per claim.
- `paper/main.pdf`: rebuilt, 9 pages.

## Why

Issue #13. The round 3 data was merged in #135, and the paper is due tomorrow.

## Who did what

| Person | Part |
|---|---|
| Joseph Etse | Asked for the update and set what it should cover |

## AI use

| Part of the change | Tool | What the AI did |
|---|---|---|
| `paper/main.tex` | Claude Code | Wrote the round 3 text and the scenario table from `results-v3/README.md`, then edited the changed paragraphs for plain wording and rechecked each number |
| `paper/CHECKLIST.md` | Claude Code | Added a row for each new claim and flagged the parts that are our own reading |
| `paper/main.pdf` | Claude Code | Rebuilt it with tectonic |

## How to check it

```
cd paper && tectonic main.tex
```

The PDF should have 9 pages and no "?" citations. Then work through the round 3 section of `paper/CHECKLIST.md`.
