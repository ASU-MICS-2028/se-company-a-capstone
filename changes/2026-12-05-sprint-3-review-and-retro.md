---
title: Sprint 3 review and retrospective, Sprint 4 backlog, burndowns
date: 2026-12-05
owner: Joseph Etse
contributors: none yet (team retro answers to follow)
issue: "#15"
pr: "#93"
ai_used: yes
---

# Sprint 3 review and retrospective, Sprint 4 backlog, burndowns

## What changed

- `docs/scrum/sprint-3-review-and-retro.md`:
  - every committed item with its result and evidence (56 of 83 points done by 6 Dec);
  - the work done outside the backlog;
  - the Sprint 2 actions, checked;
  - what went well, what didn't, and seven proposed actions for Sprint 4;
  - an empty "Team input" table for each person's own retro answers.
- `docs/scrum/burndown/burndown.py` and `sprint-3.svg`: items 20–22 finished on 4 Dec. The chart runs to 5 Dec.
- `docs/scrum/sprint-3-backlog.md`: actual remaining for 4 and 5 Dec (71). `burndown/README.md`: the Sprint 3 row now runs to 5 Dec.

- `docs/scrum/sprint-4-backlog.md`:
  - the sprint goal (the Milestone 2 demo on the real backend, plus the Milestone 2 docs);
  - 12 committed items, 38 points, in priority order, with owners and due dates;
  - stretch items, the demo script with a fallback per step, risks and ceremonies.
  - The backend offline rules (#76) move from Eric to Joseph, and the SMS outbox (#52) to Henry.
- `burndown.py` and `sprint-4.svg`: Sprint 4 added, not started.

## Why

The sprint ends Sun 6 Dec, and Sprint 4 planning (7–10 Dec) needs the review first. Anything merged before the close is added then.

## Who did what

| Person | Part |
|---|---|
| Joseph Etse | Review and retro as Scrum Master |

## AI use

| Part of the change | Tool | What the AI did |
|---|---|---|
| Review, retro and burndown | Claude Code | Gathered merge dates, reviews and commits from GitHub, wrote the review and retro from that evidence, updated the burndown script and redrew the chart |
| Sprint 4 backlog and demo script | Claude Code | Drafted the backlog from the Sprint 3 review, the open PRs and issues, the experiment plan and the Milestone 2 date; checked that the backend PRs don't yet implement the offline rules |
| Kobina's retro answers in the Team input table | Claude Code | Copied Kobina's WhatsApp answers into his row, word for word |
| Sprint 3 numbers after #72 merged (5 Dec) | Claude Code | Marked item 10 done, moved points done from 12 to 17 and the 5 Dec burndown from 71 to 66, and redrew the chart |
| Sprint 3 numbers after the backend chain, #95, the offline board stack, #86, #79 and #99 merged (6 Dec) | Claude Code | Marked items 1–6, 12–16 and 19 done, moved points done from 17 to 56 and the 6 Dec burndown to 27, and redrew the chart |

## How to check it

Compare the results table with `gh pr list --state all`. Run `python3 docs/scrum/burndown/burndown.py` (its asserts check the numbers), `python3 scripts/index.py --check` and `python3 -m unittest discover -s tests`.
