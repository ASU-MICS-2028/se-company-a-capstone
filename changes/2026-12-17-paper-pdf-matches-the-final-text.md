---
title: The committed paper PDF matches the final text
date: 2026-12-17
owner: Joseph Etse
contributors: none
issue: "#13"
pr: "#168 --event com.github.pull_request.review.submitted.v1,com.github.pull_request.state.changed.v1"
ai_used: yes
---

# The committed paper PDF matches the final text

## What changed

`paper/main.pdf` is rebuilt from the current `paper/main.tex`. The old PDF still had the round 1 and 2 figures; the new one has the three-round results (32,550 taps, 128 conflicts) and "All five staff". 9 pages.

## Why

The README and the course page link to `paper/main.pdf`, so it must match the final text (#13).

## Who did what

| Person | Part |
|---|---|
| Joseph Etse | Asked for the rebuild |

## AI use

| Part of the change | Tool | What the AI did |
|---|---|---|
| PDF rebuild and this note | Claude Code | Ran `tectonic -X compile main.tex`, checked the page count and the new figures in the text, and wrote this note |

## How to check it

`cd paper && tectonic -X compile main.tex`, then `pdftotext main.pdf - | grep 32,550`: the figure appears in the abstract, results and conclusion.
