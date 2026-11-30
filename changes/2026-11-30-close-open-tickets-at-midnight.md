---
title: Decided to close every open ticket at midnight
date: 2026-11-30
owner: Joseph Etse
contributors: none
issue: "#50"
pr: "#<PR number, once open>"
ai_used: yes
---

# Decided to close every open ticket at midnight

## What changed

A new decision: at midnight the backend cancels every ticket that is still open, with an `end_of_day` reason in the log.

## Why

The #70 review showed that yesterday's open tickets break today's queue and block those patients from joining again.

## Who did what

| Person | Part |
|---|---|
| Joseph Etse | Made the decision |

## AI use

| Part of the change | Tool | What the AI did | What a person checked or changed |
|---|---|---|---|
| Decision file and this file | Claude Code | Wrote them from Joseph's decision and the #70 review | Joseph chose closing at midnight over the other options |

## How to check it

Read the decision. Run `python3 scripts/index.py --check` and `python3 -m unittest discover -s tests`.
