---
title: 72 burst runs for H4, the analysis rerun and the paper update
date: 2026-12-17
owner: Joseph Etse
contributors: none
issue: "#13"
pr: "#<PR number, once open>"
ai_used: yes
---

# 72 burst runs for H4, the analysis rerun and the paper update

## What changed

`measured-burst-100` now has 72 runs (1 to 42 and 45 to 74), up from 25. Runs 26 to 74 are in `experiment/results-measured/measured/measured-burst-100/`, with their logs in `experiment/results-measured/logs/`. Runs 43 and 44 are kept in `excluded-laptop-sleep/` and not counted, because the laptop slept from 08:17:45 to 08:29:57 GMT during them. Runs 73 and 74 replace them.

`summary.csv`, `test-status.csv`, the results README, CAVEATS.md, RESULTS.md and the `out/` tables are updated. H4 now reads 73 of 73 runs empty within 60 s of the link coming back, with an exact two-sided 95% lower bound of 0.951. With 26 runs it was 0.87.

The figures are redrawn from the new results (`fig1-catch-up` and `fig3-failure-bounds` in `out/`; `fig1-catch-up.png` in `paper/figures/`). The paper now uses the new numbers in the abstract, the method, Table 1, RQ3, the text holds, the limits and the conclusion: 37,399 taps, 141 conflicts, 21,333 tickets, 0 of 354 runs failing, 71 holds, and H4 at 73 of 73 with a lower bound of 0.951. It also says the 72 burst runs replay only the trace's 15 failure runs, 3 to 7 times each, so H4 holds for these 15 outages and not for MTN outages in general. `paper/CHECKLIST.md` lists the new numbers to check. The root README still has the old numbers; it gets its own small PR.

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
| Analysis | Claude Code | Reran `analyse.py --no-figures` and updated the H4 lines in CAVEATS.md, then reran `analyse.py` with figures after the talk |
| Paper | Claude Code | Replaced the old totals, H4 and holds numbers in `main.tex` with the ones in RESULTS.md, added the 15-outage caveat, updated CHECKLIST.md and rebuilt the PDF |

## How to check it

Open `experiment/results-measured/README.md`, then the H4 row of `experiment/analysis/RESULTS.md`. To rebuild: `pip install -r experiment/analysis/requirements.txt`, then `python experiment/analysis/analyse.py --no-figures`; the only changes should be in RESULTS.md and `out/`. For the paper, compare each number in `paper/main.tex` with the source named in its `% src:` comment, then run `tectonic -X compile main.tex` in `paper/` (11 pages).
