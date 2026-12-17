---
title: Close risk R10 and carry the two open Act 843 questions to a pilot
date: 2026-12-16
status: accepted
deciders: Kobina Opei Jr. (R10 owner)
issue: "#14"
ai_used: yes
---

# Close risk R10 and carry the two open Act 843 questions to a pilot

**Accepted on 17 Dec** by Joseph Etse (Scrum Master), for the team: the code and documents on `main` follow it.

## Context

R10 said Act 843 compliance was unclear, with the trigger "DPC sheet not done by 4 Dec". The [ethics draft, section 3](../docs/ethics/README.md#3-regulator-question-sheet-risk-r10) now answers the sheet: D1, D2, D4 and D5 from our own decisions and sources. Two questions are still open: D3 (does dialling the USSD code and choosing "join" count as consent to one text?) and D6 (what does the Act require when the SMS gateway processes numbers outside Ghana?). Neither can be answered from the Act alone; both are for the hospital and the Data Protection Commission.

## Decision

Close R10. The mitigation it asked for is built (only the phone number, removed after 30 days, purpose notice on the web page and in the "come now" text). D3 and D6 become conditions that must be answered before any pilot with real patients.

## Options we rejected

- **Keep R10 open until D3 and D6 are answered:** they cannot be answered before 18 Dec, and the demo uses no real patient data, so they are no risk to the capstone itself. An open risk with no action left adds nothing.

## Consequences

The paper and the ethics section must say D3 and D6 are open and that a pilot needs the hospital to register with the DPC and answer them first.

## AI use

Claude Code drafted this file from the ethics draft. Kobina decides whether to accept it in the PR review.
