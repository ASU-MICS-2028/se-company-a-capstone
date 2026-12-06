---
title: AI-use tables no longer record what a person checked; the index check uses the real diff
date: 2026-12-06
owner: Joseph Etse
contributors: none
issue: "#15"
pr: "#TBD"
ai_used: yes
---

# AI-use tables no longer record what a person checked; the index check uses the real diff

## What changed

- **AI-use rule:** AGENTS.md no longer asks agents to get "What did you check?" before committing. `changes/TEMPLATE.md` drops the column. CONTRIBUTING.md no longer mentions it. `tests/test_ai_use_checked.py` is removed. [Decision](../decisions/2026-12-06-drop-the-person-checked-column.md).
- **Index check:** the CI step that refuses `index.md` edits now compares the PR with today's `main` (`HEAD^1`), not the event's base commit. An older branch no longer fails because the bot rebuilt the indexes on `main` after the branch was made (this happened to #86 and #93 on 6 Dec).

## Why

The person-checked answers were holding the backend PRs, and everything stacked on them, four days before the demo. The index check was failing PRs that don't touch any index.

## Who did what

| Person | Part |
|---|---|
| Joseph Etse | Decided to drop the rule |

## AI use

| Part of the change | Tool | What the AI did |
|---|---|---|
| Rule removal, index check, decision, this file | Claude Code | Made the edits and wrote the files, at Joseph's request. Ran `scripts/index.py --check` and the repo's unit tests |

## How to check it

Run `python3 scripts/index.py --check` and `python3 -m unittest discover -s tests`. On a PR branch made before the latest bot rebuild, the "PR does not edit a generated index" step passes.
