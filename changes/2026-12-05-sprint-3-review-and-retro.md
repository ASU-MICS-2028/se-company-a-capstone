---
title: Sprint 3 review and retrospective, burndown to 5 Dec
date: 2026-12-05
owner: Joseph Etse
contributors: none yet (team retro answers to follow)
issue: "#15"
pr: "#PRNUM"
ai_used: yes
---

# Sprint 3 review and retrospective, burndown to 5 Dec

## What changed

- `docs/scrum/sprint-3-review-and-retro.md`:
  - every committed item with its result and evidence (12 of 83 points done by 5 Dec);
  - the work done outside the backlog;
  - the Sprint 2 actions, checked;
  - what went well, what didn't, and seven proposed actions for Sprint 4;
  - an empty "Team input" table for each person's own retro answers.
- `docs/scrum/burndown/burndown.py` and `sprint-3.svg`: items 20–22 finished on 4 Dec. The chart runs to 5 Dec.
- `docs/scrum/sprint-3-backlog.md`: actual remaining for 4 and 5 Dec (71). `burndown/README.md`: the Sprint 3 row now runs to 5 Dec.

## Why

The sprint ends Sun 6 Dec, and Sprint 4 planning (7–10 Dec) needs the review first. Anything merged before the close is added then.

## Who did what

| Person | Part |
|---|---|
| Joseph Etse | Review and retro as Scrum Master |

## AI use

| Part of the change | Tool | What the AI did | What a person checked or changed |
|---|---|---|---|
| Review, retro and burndown | Claude Code | Gathered merge dates, reviews and commits from GitHub, wrote the review and retro from that evidence, updated the burndown script and redrew the chart | Joseph read the full review and retro and agreed the proposed actions |

## How to check it

Compare the results table with `gh pr list --state all`. Run `python3 docs/scrum/burndown/burndown.py` (its asserts check the numbers), `python3 scripts/index.py --check` and `python3 -m unittest discover -s tests`.
