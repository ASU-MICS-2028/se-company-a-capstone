---
title: AI-use tables no longer record what a person checked
date: 2026-12-06
status: accepted
deciders: Joseph Etse (Scrum Master), for the team
issue: "#15"
ai_used: yes
---

# AI-use tables no longer record what a person checked

## Context

Since 30 Nov (#74), every AI-use row needed the person's own answer to "What did you check?", and a test failed the build if a row said "not yet checked". On 6 Dec, with four days to the Milestone 2 demo, five backend PRs (#62, #70, #80, #81, #82) and everything stacked on them (#95, the offline board stack and the demo build) were waiting only on those answers.

## Decision

- The AI-use table keeps three columns: the part of the change, the tool, and what the AI did. The "What a person checked or changed" column is dropped from the template.
- Agents no longer have to ask "What did you check?" before committing, and nothing blocks a merge on that column.
- The test that failed on "not yet checked" (`tests/test_ai_use_checked.py`) is removed.
- Existing change files keep their fourth column as written. Nobody has to edit them.

AI use is still declared in every change file, as the brief requires (section 7). The paper's AI Use Declaration is still compiled from these tables.

## Options we rejected

- **Keep the rule, chase each answer:** it has held five PRs since 4 Dec and the demo is on Thu 10 Dec.
- **Fill the answers in for people:** it would put words in someone's mouth in a record the paper quotes.

## Consequences

- PRs merge once they are reviewed and CI passes. Old rows that say "not yet checked" no longer fail the build.
- The paper's AI Use Declaration says what each tool did, and no longer what each person checked.
- Each owner must still be able to explain their change at ASERC Q&A (AGENTS.md, "Plan in small steps").

## AI use

Claude Code wrote this file and the changes listed in its change file, at Joseph's request.
