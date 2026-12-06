---
title: Sprint 3 close, 74 of 83 points
date: 2026-12-06
owner: Joseph Etse
contributors: none
issue: "#15"
pr: "#108 --event com.github.pull_request.review.submitted.v1,com.github.pull_request.state.changed.v1"
ai_used: yes
---

# Sprint 3 close, 74 of 83 points

## What changed

- The Sprint 3 review marks items 8 (USSD, #105), 9 (diagrams, #106) and 17 (personas #99, user flows and low-fi wireframes #100) done on 6 Dec.
- Points done move from 56 to 74. The 6 Dec burndown moves from 27 to 9, and the chart is redrawn.
- The sprint goal is now "partly met": everything in the slice is on `main` except the "come now" text (#52).

## Why

These PRs merged on the evening of 6 Dec, before the sprint ended at 23:59.

## Who did what

| Person | Part |
|---|---|
| Joseph Etse | Sprint 3 close as Scrum Master |

## AI use

| Part of the change | Tool | What the AI did |
|---|---|---|
| Review, backlog and burndown numbers | Claude Code | Marked the three items done from the merged PRs, moved the totals and the burndown, and redrew the chart |

## How to check it

From `docs/scrum/burndown/`, run `python3 burndown.py`. Its assert expects the Sprint 3 line to end at 9.
