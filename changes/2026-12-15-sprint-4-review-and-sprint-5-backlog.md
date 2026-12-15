---
title: Sprint 4 review and retro, Sprint 5 backlog, burndowns
date: 2026-12-15
owner: Joseph Etse
contributors: none yet (team retro answers to follow)
issue: "#15"
pr: "#TBD"
ai_used: yes
---

# Sprint 4 review and retro, Sprint 5 backlog, burndowns

## What changed

- `docs/scrum/sprint-4-review-and-retro.md`: each of the 12 committed items with its result and evidence (23 of 38 points done), the Milestone 2 demo on 10 Dec step by step, work outside the backlog, the Sprint 3 actions checked, a retro drafted from the record for the team to confirm, five proposed actions, and an empty "Team input" table.
- `docs/scrum/sprint-5-backlog.md`: Sprint 5 (11–18 Dec) reconstructed on 15 Dec from the work in flight: 17 items, 47 points, 23 done by 15 Dec. It says which work the Scrum Master took over with AI help.
- `docs/scrum/burndown/burndown.py`: Sprint 4 filled in to 10 Dec (it still showed "not started"), Sprint 5 added up to 15 Dec. `sprint-4.svg` redrawn, `sprint-5.svg` new.
- `docs/scrum/sprint-4-backlog.md`: the actual column of its burndown table. `burndown/README.md`: the Sprint 5 row and notes on Sprints 4 and 5.

## Why

Issue #15 asks for a backlog, a burndown and a retro per sprint. Sprint 4 ended on 10 Dec with no review written, and Sprint 5 had no backlog recorded.

## Who did what

| Person | Part |
|---|---|
| Joseph Etse | Asked for the records as Scrum Master |

## AI use

| Part of the change | Tool | What the AI did |
|---|---|---|
| Sprint 4 review and retro | Claude Code | Checked each item's Done-when against PR merge times, issue close times, reviews, commits and CI logs on GitHub, then wrote the review and drafted the retro from that evidence |
| Sprint 5 backlog | Claude Code | Listed the work in flight from PRs and issues, estimated the points, and wrote the backlog |
| Burndown script and charts | Claude Code | Added the Sprint 4 and 5 items and dates with their PR numbers, wrote the asserts, and redrew the charts |

## How to check it

Compare the results tables with `gh pr list --state all --json number,mergedAt` and `gh issue list --state all --json number,closedAt`. Run `python3 docs/scrum/burndown/burndown.py` (its asserts check the numbers), `python3 scripts/index.py --check` and `python3 -m unittest discover -s tests`.
