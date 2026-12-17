---
title: Generate the AI-use log from changes/ with a script, not by hand
date: 2026-12-16
status: accepted
deciders: Kobina Opei Jr. (#14 owner)
issue: "#14"
ai_used: yes
---

# Generate the AI-use log from changes/ with a script, not by hand

**Accepted on 17 Dec** by Joseph Etse (Scrum Master), for the team: the code and documents on `main` follow it.

## Context

Plan 14 says the AI Use Declaration is compiled from `changes/`, filtered on `ai_used: yes`. On 16 Dec there were 89 change files and 222 rows of AI use, and each merged PR adds more before 18 Dec. Copying them by hand would go out of date and could miss the rows where no check by a person is recorded.

## Decision

`scripts/ai_declaration.py` reads every change file and writes `docs/ethics/ai-use-log.md`. Nobody edits the log by hand: to fix it, fix the change file and rerun the script. `--check` exits 1 when the log is stale. The declaration in the paper is written by the team from this log.

## Options we rejected

- **Write the declaration straight from memory:** easy to over-claim, for example that every AI output was checked by a person.
- **Run the script in CI:** it would edit a shared workflow file that other open PRs may touch. Running it once before submission is enough.

## Consequences

- Run `python3 scripts/ai_declaration.py` after the last PR merges, before submission.
- The log shows where checks are missing, so the declaration has to say so or the owners have to fill them in.

## AI use

Claude Code proposed this and wrote the script and this file at Kobina's request.
