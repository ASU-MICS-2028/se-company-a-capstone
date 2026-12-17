---
title: "Paper: load test results"
date: 2026-12-17
owner: Joseph Etse
contributors: none
issue: "#13"
pr: "#<PR number, once open>"
ai_used: yes
---

# Paper: load test results

## What changed

A new Results subsection, "Load on one server", reports the 6 December load test:
- 25 users across 4 clinics: 2,859 requests in 60 s, no failures, 95th percentile 23 ms
- a burst to 100 users across 20 clinics: 16,513 requests in 120 s, no failures, 95th percentile 400 ms; two staff actions reached 510 ms against the 500 ms target
- a new web patient showed on the board within 15 s in 10 of 10 tries

It also says how the test was weakened: Locust shared the machine, and the web limits were raised. The PDF is rebuilt; it is now 10 pages, with the last page holding only references.

## Why

The load test was on the slides (backup slide B-905) but not in the paper.

## Who did what

| Person | Part |
|---|---|
| Joseph Etse | Asked for it; owns the paper |

## AI use

| Part of the change | Tool | What the AI did |
|---|---|---|
| The subsection | Claude Code | Wrote it from `docs/performance/2026-12-06-integrated-load-test.md` and checked each number against that report |
| This note | Claude Code | Wrote it |

## How to check it

Compare the subsection in `paper/main.pdf` (Results, "Load on one server") with the tables in `docs/performance/2026-12-06-integrated-load-test.md`.
