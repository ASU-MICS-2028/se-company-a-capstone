---
title: The 30 open decisions are accepted or superseded
date: 2026-12-17
owner: Joseph Etse
contributors: none
issue: "none (a records tidy-up across decisions/)"
pr: "#<PR number, once open>"
ai_used: yes
---

# The 30 open decisions are accepted or superseded

## What changed

- 27 decisions marked `proposed` are now `accepted`, each with a line saying so: what they describe is on `main`. This includes Henry's M/M/c range, whose 14 Dec update already matches the backend's accepted M/M/c decision.
- Three are superseded:
  - The ngrok tunnel and Oracle VM (24 Nov), by a new decision recording the Google Cloud VM.
  - The 15 Dec decision that the model stays in `intelligence/`, by the 17 Dec decision to serve it by default.
  - Update texts every 15 minutes (3 Dec), by a new decision: no update texts for now.

## Why

These were written and acted on, but nobody changed their status. Joseph Etse, as Scrum Master, closed them out for the team on 17 Dec.

## Who did what

| Person | Part |
|---|---|
| Joseph Etse | Decided which to accept and which to supersede |

## AI use

| Part of the change | Tool | What the AI did |
|---|---|---|
| Sorting the 30 | Claude Code | Checked each against the code and later decisions, and proposed accept or supersede |
| Status lines and two new decisions | Claude Code | Edited the statuses and wrote the two superseding decisions |

## How to check it

`grep -l '^status: proposed' decisions/*.md` lists only `TEMPLATE.md`.
