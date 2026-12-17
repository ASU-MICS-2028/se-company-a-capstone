---
title: Role-based staff login, with one seeded account per role
date: 2026-12-03
status: accepted
deciders: Joseph Etse (Scrum Master)
issue: "#91"
ai_used: yes
---

# Role-based staff login, with one seeded account per role

**Accepted on 17 Dec** by Joseph Etse (Scrum Master), for the team: the code and documents on `main` follow it.

## Context

Contract v0.2 protects staff endpoints with a bearer token with the `staff` role. The demo was going to use pre-made, seeded tokens. The proposal (§7) promised role-based staff login. The requirements draft (#5, PR #86) flagged the gap.

## Decision

- Staff log in with a role account. Each role (for example nurse, records, administrator) may do only its own actions.
- The demo seeds one account per role, instead of pre-made tokens.
- Passwords are stored only as hashes.

This refines the contract's token approach. It does not change the [contract-freeze decision](2026-11-24-freeze-the-api-contract-at-v0-2.md). The backend owner chooses the API shape, for example a login endpoint that returns a role-scoped token.

## Options we rejected

- **Pre-made tokens only:** it does not show who did what by role, and the proposal promised login.
- **One shared staff account:** the event log could not tell roles apart.

## Consequences

- FR30, SEC06 and CON09 in the requirements matrix follow this decision.
- Issue #91 holds the work: the roles and their actions, a seeded account per role, password hashing, the contract addition and tests. It links to #8.
- Adding login changes the contract, so it needs its own decision and a version bump, as the freeze decision says.

## AI use

Claude Code drafted this file from Joseph's answer of 3 Dec. Joseph made the decision.
