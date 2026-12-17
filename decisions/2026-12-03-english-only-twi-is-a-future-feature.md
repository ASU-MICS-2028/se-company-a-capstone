---
title: English only for now; Twi is a possible future feature
date: 2026-12-03
status: accepted
deciders: Joseph Etse (Scrum Master)
issue: "#5"
ai_used: yes
---

# English only for now; Twi is a possible future feature

**Accepted on 17 Dec** by Joseph Etse (Scrum Master), for the team: the code and documents on `main` follow it.

## Context

The [scope cut](2026-11-23-cut-scope-to-fit-milestone-2.md) (accepted) lists Twi message templates as a Should. Our research shows no use case for Twi: all survey patients chose English (finding A14). Twi rested on the proposal's fictional primary user.

## Decision

USSD and SMS messages are in English only. Twi moves from Should to Won't for this release. It is a possible future feature if a need appears.

This refines the scope cut's Twi line. The scope cut itself is not edited.

## Options we rejected

- **Keep Twi as a Should:** it needs a translator and a checker, and no participant asked for it.

## Consequences

- UST05 is retired to Won't, and US12 no longer covers Twi.
- The contract keeps its `language` field, and `tw` already falls back to English. The backend owner decides whether to keep or drop the language screen in the USSD menu; dropping it changes the contract.
- The budget (#89) has no translation cost.

## AI use

Claude Code drafted this file from Joseph's answer of 3 Dec. Joseph made the decision.
