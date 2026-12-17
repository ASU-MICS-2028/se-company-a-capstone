---
title: 72 burst runs for H4 and the analysis rerun
date: 2026-12-17
owner: Joseph Etse
contributors: none
issue: "#13"
pr: "#<PR number, once open>"
ai_used: yes
---

# 72 burst runs for H4 and the analysis rerun

## What changed

`measured-burst-100` now has 72 runs (1 to 42 and 45 to 74), up from 25. Runs 26 to 74 are in `experiment/results-measured/measured/measured-burst-100/`, with their logs in `experiment/results-measured/logs/`. Runs 43 and 44 are kept in `excluded-laptop-sleep/` and not counted, because the laptop slept from 08:17:45 to 08:29:57 GMT during them. Runs 73 and 74 replace them.

`summary.csv`, `test-status.csv`, the results README, CAVEATS.md, RESULTS.md and the `out/` tables are updated. H4 now reads 73 of 73 runs empty within 60 s of the link coming back, with an exact two-sided 95% lower bound of 0.951. With 26 runs it was 0.87.

## Why

With 26 runs, even 26 of 26 could not show a share above the plan's 95%. 72 burst runs plus the 1 `measured-100` run with a link drop is enough for the lower bound to pass 0.95 if every run passes (#13).

## Who did what

| Person | Part |
|---|---|
| Joseph Etse | Asked for the runs, set the rules (new seeds, no SMS, dropping the runs hit by the laptop sleep) and reviews the data |

## AI use

| Part of the change | Tool | What the AI did |
|---|---|---|
| Runs 26 to 74 | Claude Code | Ran them on a local stack from `13-measured` at 67efe20 with the dry worker and no gateway keys, and moved runs 43 and 44 aside after the laptop sleep |
| `results-measured/` files | Claude Code | Copied the runs and logs in, rebuilt `summary.csv`, added the `test-status.csv` rows and updated the README tables |
| Analysis | Claude Code | Reran `analyse.py --no-figures` and updated the H4 lines in CAVEATS.md |

## How to check it

Open `experiment/results-measured/README.md`, then the H4 row of `experiment/analysis/RESULTS.md`. To rebuild: `pip install -r experiment/analysis/requirements.txt`, then `python experiment/analysis/analyse.py --no-figures`; the only changes should be in RESULTS.md and `out/`.
