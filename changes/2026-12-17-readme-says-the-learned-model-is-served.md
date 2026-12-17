---
title: The README says the learned wait model is served
date: 2026-12-17
owner: Joseph Etse
contributors: none
issue: "#9"
pr: "#179"
ai_used: yes
---

# The README says the learned wait model is served

## What changed

Three places in the README still said the backend serves the naive rule and the learned model is "not wired in". Since 17 Dec it serves the learned model by default, with the naive rule as the fallback. The architecture diagram, the wait-time section and the next steps now say so, and the wait-time section links the decision that next in line always gets the text.

## Why

Found while tracing missing texts in the user tests: the live predictor is `gbm` (decisions/2026-12-17-serve-the-learned-wait-model-by-default.md).

## Who did what

| Person | Part |
|---|---|
| Joseph Etse | Asked for the README to match the product |

## AI use

| Part of the change | Tool | What the AI did |
|---|---|---|
| README lines and this note | Claude Code | Rewrote the three lines after checking the predictor setting on the VM and in `backend/app/predictor.py` |

## How to check it

`grep -n "not wired" README.md` finds nothing; `backend/app/predictor.py` picks `gbm` when `PREDICTOR` is unset.
