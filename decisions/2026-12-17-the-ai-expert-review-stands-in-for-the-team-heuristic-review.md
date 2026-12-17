---
title: The AI expert review of the built screens stands in for the team's heuristic review of the Figma prototype
date: 2026-12-17
status: accepted
deciders: Joseph Etse (#30 owner)
issue: "#30"
ai_used: yes
---

# The AI expert review of the built screens stands in for the team's heuristic review of the Figma prototype

## Context

Plan 30 asked for a heuristic evaluation (Nielsen's 10) of the Figma prototype by three or more teammates, each problem rated by severity. What was done on 16 Dec is a heuristic evaluation by one AI reviewer (Claude Code) of the built screens on all three channels: 28 findings, each rated 0 to 4 ([heuristic-review.md](../docs/ux/evaluation/heuristic-review.md)). The deadline was 17 Dec.

## Decision

We accept the AI review in place of the team review. The built screens are what patients and staff use, so reviewing them is worth more than reviewing the prototype, and one more person later reviewed the colours and layout by hand ([results](../docs/ux/evaluation/results.md)).

## Options we rejected

- **Three teammates re-rate the 28 findings:** a team check, but no time before the talk.
- **Review the Figma prototype as planned:** the built screens had moved on from it.

## Consequences

- The ratings are one reviewer's predictions, not checked by a person. The evaluation README says so in its limits.
- Every finding is accounted for in the [problem log](../docs/ux/evaluation/problem-log.md).

## AI use

Claude Code did the review and wrote this file. Joseph Etse decided to accept it.
