---
title: Speed figures for the integrated system, and the last #18 boxes
date: 2026-12-06
owner: Kobina Opei Jr.
contributors: none
issue: "#18"
pr: "#<PR number, once open>"
ai_used: yes
---

# Speed figures for the integrated system, and the last #18 boxes

## What changed

- `docs/performance/2026-12-06-integrated-load-test.md`: latency and throughput of the whole system on `main`, in three load runs (0 failures in all; 95 % of answers under 30 ms at pilot size; 138 requests a second in a 100-user burst on one process), and the time until a new web patient shows on the board (under 15 s in 10 of 10).
- `docs/performance/board_locustfile.py`: the staff board's polling, run alongside the team's `docs/quality/locustfile.py`, which is unchanged.
- `plans/18-...md`: all three `Done when` boxes ticked, status done.
- `scripts/demo.sh`: the backend's log goes to the temp folder, so a run no longer leaves `backend/uvicorn.log` in the repo.

## Why

Issue #18's last box: basic performance figures (latency, throughput). The other two boxes became true when the backend stack and PR #97 merged on 6 Dec.

## Who did what

| Person | Part |
|---|---|
| Kobina Opei Jr. | Owns #18; asked for the figures and checked them (below) |

## AI use

| Part of the change | Tool | What the AI did | What a person checked or changed |
|---|---|---|---|
| Load runs, board load file, results write-up, plan ticks, demo script log path | Claude Code | Wrote the board load file, ran the three load runs and the Playwright timing on a cloud machine, wrote the results, and found that ticket 901 of a day answers 500 | Kobina read the results (6 Dec) |

## How to check it

Follow "Run it again" in `docs/performance/2026-12-06-integrated-load-test.md`. Run B should show 0 failures and a 95th percentile in the tens of milliseconds; your laptop's numbers will differ from ours.
