---
title: Adwoa, the primary persona, reads short English menus; Twi is a nice-to-have
date: 2026-12-06
status: accepted
deciders: Liza Aikins (Requirements and UX lead), after asking the team
issue: "#6"
ai_used: yes
---

# Adwoa, the primary persona, reads short English menus; Twi is a nice-to-have

**Accepted on 17 Dec** by Joseph Etse (Scrum Master), for the team: the code and documents on `main` follow it.

## Context

The proposal (§2) says our primary persona, Adwoa Boateng, "reads Twi more easily than English", and its use case has her pick Twi in the USSD menu. On 3 Dec we [moved Twi messages to Won't](2026-12-03-english-only-twi-is-a-future-feature.md): English only, with Twi as a possible future feature. As written, our primary persona no longer fits our own decision.

Many Twi speakers can't read Twi, and those who can often read English as well. We have no figures for this. What we do have:

- **P01:** a Twi-speaking trader, interviewed mostly in Twi, compared our idea to the MoMo USSD menu herself.
- **A9:** all 3 survey patients had used a code like `*170#` on their own.

## Decision

Adwoa speaks Twi. She reads short English menus she uses often, such as MoMo `*170#`, but long English messages are hard for her. The rest of her persona (name, age, job, town, button phone) stays as in the proposal. Twi messages are a nice-to-have for later.

## Options we rejected

- **Keep "reads Twi more easily" and flag the gap:** the persona would argue against a decision we had already made, with nothing in our research to support it.
- **Replace Adwoa with a new primary persona:** the proposal and its use case are built around her, and the course asks us to use one persona consistently.

## Consequences

- `docs/ux/personas.md` uses the new wording.
- Every screen and text must stay short, plain English with the numbers first (USE04, CON08), because that is what makes English work for Adwoa.
- The usability tests (#30) should check that someone like Adwoa can follow the USSD menu and the "come now" text in English.
- The proposal's use case (Adwoa picks Twi) is out of date. The paper and the talk use the new wording.

## AI use

Claude Code drafted this file. Liza raised the point about reading Twi, asked the team, and chose the new wording.
