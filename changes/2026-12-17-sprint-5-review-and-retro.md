---
title: Sprint 5 review and retro, burndown to 17 Dec, final board export
date: 2026-12-17
owner: Joseph Etse
contributors: none
issue: "#15"
pr: "#169"
ai_used: yes
---

# Sprint 5 review and retro, burndown to 17 Dec, final board export

## What changed

- New `docs/scrum/sprint-5-review-and-retro.md`: each committed item with its evidence, the work that wasn't on the backlog, the numbers (34 of 47 points done by 17 Dec; the paper and the talk, 13 points, still open), the Sprint 4 actions checked, and a drafted "went well / didn't / actions" for the team to confirm after 18 Dec.
- The Sprint 5 burndown runs to 17 Dec (`burndown.py`, `sprint-5.svg`, the burndown README).
- New `docs/scrum/board/2026-12-17-board-export.md`: the board as it stood at 00:46 UTC on 17 Dec.
- Plan 15: the retro and board-export boxes ticked, and a log line.

## Why

Issue #15 asks for a retro per sprint and a board export at the end. The repo is submitted on 17 Dec, a day before the sprint ends.

## Who did what

| Person | Part |
|---|---|
| Joseph Etse | Asked for the records |

## AI use

| Part of the change | Tool | What the AI did |
|---|---|---|
| Sprint 5 review and retro | Claude Code | Wrote it from GitHub data (merge times, issue states, reviews, CI logs), and drafted the went well, didn't and actions sections for the team to confirm |
| Burndown and board export | Claude Code | Added the merge dates to `burndown.py`, redrew the chart, and built the export from `gh project item-list` |
| Plan 15 and this note | Claude Code | Ticked the boxes and wrote the note |

## How to check it

`python3 docs/scrum/burndown/burndown.py` should print "wrote ..." with no assertion error; its Sprint 5 line ends at 13 points left on 17 Dec. Compare the review's item table with `gh pr list --state merged --search "merged:2026-12-11..2026-12-17"`.
