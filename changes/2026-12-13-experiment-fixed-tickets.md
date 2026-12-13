---
title: The experiment's script taps the same tickets in the outage run and its reference run
date: 2026-12-13
owner: Joseph
contributors: none
issue: "#13"
pr: "#127"
ai_used: yes
---

# The experiment's script taps the same tickets in the outage run and its reference run

## What changed

The harness's "nurse" (`frontend/e2e/lib/script.ts`) now plans every tap of a run (which ticket, which action) from the seeded starting queue before the run starts, then carries it out. It used to choose from what was on screen at each step. A planned step whose ticket has no matching button (a patient cancelled it, say) is skipped and counted (`skipped` in `metrics.json` and `summary.csv`), never swapped for another ticket.

## Why

In the first runs (#125), most of the "silent differences" against the reference run came from the script, not the board. Offline, the board doesn't see the cloud's USSD joins and cancels, so the same seed picked a neighbouring ticket in one of the two runs. With the tickets fixed in advance, a difference in the final queue is the board's. Issue #13, results README limit 1.

## Who did what

| Person | Part |
|---|---|
| Joseph | Asked for the change |

## AI use

| Part of the change | Tool | What the AI did |
|---|---|---|
| `planTaps` and `tapPlan` in `script.ts`, the core-grid wiring | Claude Code | Wrote the code |
| `tests/unit/script.pw.ts` | Claude Code | Wrote three unit tests: same seed gives the same plan, every step is an allowed move, the plan stops when the queue runs dry |
| `skipped` column in `scripts/experiment.py` | Claude Code | Added it |

## How to check it

```
cd frontend/e2e && npm run test:unit
```

All tests pass, including `script.pw.ts`. In an experiment run, `ref_taps_differ` in `summary.csv` should be 0.
