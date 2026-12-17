---
title: Per-tap bound printed as 8.01e-05, not 8.00e-05
date: 2026-12-17
owner: Joseph Etse
contributors: none
issue: "#13"
pr: "#<PR number, once open>"
ai_used: yes
---

# Per-tap bound printed as 8.01e-05, not 8.00e-05

## What changed

The H1 and H2 lines in `analyse.py` now print the bound from `upper_one_sided` directly. Before, they printed the value already rounded to 6 decimal places for `bounds.csv`, so 0.0000801 came out as 8.00e-05. RESULTS.md and `out/hypotheses.*` now say 8.01e-05. The paper's abstract and RQ1 text, and CHECKLIST.md, say 8.01 too, and the PDF is rebuilt. Table 1 still shows 0.000080, which is right at 6 decimal places.

## Why

For 0 failures in 37,399 taps the exact bound is 1 − 0.05^(1/37,399) = 8.01 × 10⁻⁵. The README (PR #198) already uses 8.01. The other bounds round the same either way.

## Who did what

| Person | Part |
|---|---|
| Joseph Etse | Asked for the fix and reviews it |

## AI use

| Part of the change | Tool | What the AI did |
|---|---|---|
| `analyse.py`, RESULTS.md, `out/hypotheses.*` | Claude Code | Changed the two f-strings and reran `analyse.py --no-figures`; only the H1 line changed |
| Paper | Claude Code | Changed 8.00 to 8.01 in `main.tex` and CHECKLIST.md and rebuilt the PDF |

## How to check it

`python3 -c "print(1 - 0.05 ** (1 / 37399))"` gives 8.0099e-05. Then rerun `python experiment/analysis/analyse.py --no-figures`; the H1 row should say 8.01e-05.
