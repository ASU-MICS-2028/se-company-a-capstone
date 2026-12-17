---
title: Next in line always gets the come-now text
date: 2026-12-17
status: accepted
deciders: Joseph Etse
issue: "#52"
ai_used: yes
---

# Next in line always gets the come-now text

**Accepted on 17 Dec** by Joseph Etse (Scrum Master), for the team: the code and documents on `main` follow it.

## Context

[The decision to serve the learned wait model](2026-12-17-serve-the-learned-wait-model-by-default.md) says the "come now" text goes once the low end of the model's range is inside the patient's travel band. On the VM on 17 Dec the model's range for the first patient in line started at 23 minutes (one nurse on duty). So a patient who chose "Under 15 min" was never texted, even at the front of the line. In the user tests that night, every "under 15" ticket (four of them) got no text, while "15 to 30" and "30 to 60" tickets were texted within a second.

## Decision

A waiting patient is also texted once they are next in line: their place is no further back than the number of staff on duty. The travel-band rule stays for everyone else. With no staff on duty there is no wait range and no text, as before.

## Options considered

- **Lower the model's range:** the model was trained on simulated days; changing its output by hand would break what the paper reports.
- **Use the naive rule only for the text:** two rules for one wait would disagree on the ticket page.

## Consequences

- An "under 15" patient is told to come when they are next, so they may wait a few minutes at the desk. That is better than never being told.
- This refines one consequence of the learned-model decision; the rest of it stands.

## AI use

Claude Code found the cause from the VM's tickets and outbox, wrote the rule, its test and this file. Joseph ran the user tests that showed the problem.
