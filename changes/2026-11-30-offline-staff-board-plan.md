---
title: "Plan for the offline staff board: a local copy, an outbox, and replay on reconnect"
date: 2026-11-30
owner: Kobina Opei Jr.
contributors: none
issue: "#10"
pr: "#77"
ai_used: yes
---

# Plan for the offline staff board: a local copy, an outbox, and replay on reconnect

## What changed

- A proposed decision: [the offline staff board works from a local copy and replays its actions when the connection is back](../decisions/2026-11-30-offline-staff-board-works-from-a-local-copy-and-replays-on-reconnect.md).
- It says what keeps working during an outage, how the clinic's queue is put back together afterwards, and the five optional contract additions the backend needs.
- No code yet. The build follows in its own PRs once Eric has seen the contract additions.

## Why

The offline staff board became a Must on 29 Nov ([scope decision](../decisions/2026-11-23-cut-scope-to-fit-milestone-2.md), survey finding F11: weekly power or internet cuts). Kobina chose to plan it before design polish and the accessibility pass, because it depends on contract additions from Eric.

## Who did what

| Person | Part |
|---|---|
| Kobina Opei Jr. | Chose to do offline first, questioned the plan, agreed it |
| Joseph Etse | Reviewed the plan as the design for #76 and asked for the fixes above |
| Eric Sunu | To agree the contract additions (review requested) |

## AI use

| Part of the change | Tool | What the AI did | What a person checked or changed |
|---|---|---|---|
| The decision and this file | Claude Code | Drafted the design from the scope decision, the survey findings and contract v0.2, and listed the contract additions | Kobina read the plan, asked which board point 7 means and whether the board carries on from where staff left off after an outage, and agreed with it; Claude made point 7 say "staff board" after that question |
| Fixes after Joseph's review (1 Dec) | Claude Code | Added keys until the end of the service day, no replay of yesterday's commands, the cloud stopping at 900, one device taking walk-ins offline, when texts are held, device clock checks and masked numbers in the local copy | Kobina chose "only the front-desk board" takes walk-ins offline, and read the draft |

## How to check it

Read the decision. Then run `python3 scripts/index.py --check` and `python3 -m unittest discover -s tests`: both pass.
