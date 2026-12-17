---
title: Give the purpose notice on the web join page and in the first text, not on a USSD screen
date: 2026-12-03
status: accepted
deciders: Liza Aikins (Requirements and UX lead)
issue: "#5"
ai_used: yes
---

# Give the purpose notice on the web join page and in the first text, not on a USSD screen

**Accepted on 17 Dec** by Joseph Etse (Scrum Master), for the team: the code and documents on `main` follow it.

## Context

The proposal (§9) promises a purpose notice on the first USSD screen, following Ghana's Data Protection Act, 2012 (Act 843): people should know why we collect their phone number. The contract's USSD menu has no such screen. A USSD reply is at most 160 characters and must arrive within 10 s (CON08), and every extra screen is one more step for a patient on a button phone. The first draft (PR #86) left SEC12 as a Should until decided.

## Decision

SEC12 is a **Must**, delivered in two places:

- **The web join page** says, before the patient sends, what the number is used for (texts about their place in the queue) and when it is removed (30 days after the visit).
- **The first text each patient gets** says it in one short sentence. That reaches USSD patients and desk patients who give a number.

No extra USSD screen.

## Options we rejected

- **A notice screen at the start of the USSD menu (the proposal):** one more step on the channel where every step costs the most, and the contract has no room for it.
- **Leave it as a Should:** it is a legal promise in the proposal, and on the web page it costs almost nothing.

## Consequences

- The patient web page (#10) adds one or two sentences above the send button.
- The SMS templates add one sentence to the first text. If the text goes over 160 characters, it becomes two parts; the backend owner (#8) picks the wording to keep it to one.
- A USSD patient sees the notice after joining, not before. The paper should say so honestly.

## AI use

Claude Code proposed this split and drafted the file. Liza agreed to it.
