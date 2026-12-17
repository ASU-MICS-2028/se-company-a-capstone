---
title: Refresh the AI-use log before submission
date: 2026-12-17
owner: Kobina Opei Jr.
contributors: none
issue: "#14"
pr: "#<PR number, once open>"
ai_used: yes
---

# Refresh the AI-use log before submission

## What changed

`docs/ethics/ai-use-log.md` regenerated with `python3 scripts/ai_declaration.py`: 146 change files, all with AI use, 360 rows.

## Why

The log was out of date (`--check` failed) after the PRs merged since 16 Dec. [Plan 14](../plans/14-ethics-social-impact-and-ai-use-declaration.md) says to rerun it before submitting. Run it once more if more PRs merge before the deadline.

## Who did what

| Person | Part |
|---|---|
| Kobina Opei Jr. | Owner of #14; asked for the repo to be kept current |

## AI use

| Part of the change | Tool | What the AI did |
|---|---|---|
| The log | Claude Code (Anthropic) | Ran the script and opened this PR |

## How to check it

`python3 scripts/ai_declaration.py --check` passes on this branch.
