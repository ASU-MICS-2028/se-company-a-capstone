---
title: Remove phone numbers after 30 days instead of hashing them for analytics
date: 2026-12-03
status: accepted
deciders: Liza Aikins (Requirements and UX lead)
issue: "#5"
ai_used: yes
---

# Remove phone numbers after 30 days instead of hashing them for analytics

**Accepted on 17 Dec** by Joseph Etse (Scrum Master), for the team: the code and documents on `main` follow it.

## Context

The proposal (§7) promises that phone numbers are hashed for analytics. The contract says nothing about hashing. The [retention decision](2026-12-03-keep-phone-numbers-30-days-then-remove-them.md) (proposed) removes each ticket's phone number 30 days after the service day and keeps the ticket and event history without numbers.

## Decision

Don't hash phone numbers. The analytics (average wait, patients per hour, the paper's evaluation) use ticket and event history, which needs no phone number. After 30 days there is no number left to hash. This is CON15 in the requirements matrix.

## Options we rejected

- **Hash the numbers as the proposal says:** work with no requirement behind it. A hash of a Ghana mobile number is also easy to reverse by trying all of them, so it would protect less than it seems.

## Consequences

- No hashing code in the backend (#8).
- The paper and the ethics section (#14) say the proposal's hashing was replaced by removal after 30 days, and why.
- If we ever need to count repeat visits by the same patient, this decision has to be revisited.

## AI use

Claude Code proposed dropping the hashing and drafted the file, including the point that a hashed phone number is easy to reverse. Liza agreed to it.
