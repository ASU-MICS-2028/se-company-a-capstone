---
title: Second experiment runs, with the request timeout and fixed tickets
date: 2026-12-13
owner: Joseph
contributors: none
issue: "#13"
pr: "#128"
ai_used: yes
---

# Second experiment runs, with the request timeout and fixed tickets

## What changed

`experiment/results-v2/` holds the second runs of the offline board experiment (13 Dec). They are the cut, lost-replies and flapping cells at all four sizes, 5 runs each, and ablations A1–A4 on the 25-action cells. The code includes the 10 s request timeout (#126) and the fixed-ticket script (#127). The README compares the results with the first runs (#125), above all the silent-difference column. The measured cells wait for a working-day MTN trace.

## Why

Issue #13. The first runs showed that the board had no request timeout (#124), and that most silent differences against the reference run came from the script, not the board.

## Who did what

| Person | Part |
|---|---|
| Joseph | Asked for the runs |

## AI use

| Part of the change | Tool | What the AI did |
|---|---|---|
| Runs and `experiment/results-v2/` | Claude Code | Rebuilt the local stack, ran the batch, exported the files, made `summary.csv` and `test-status.csv`, and wrote the README |

## How to check it

Open `experiment/results-v2/README.md`, then `summary.csv`. To check for personal data: `grep -rE '(^|[^0-9a-f-])\+?233[0-9]{9}([^0-9]|$)' experiment/results-v2` finds nothing.
