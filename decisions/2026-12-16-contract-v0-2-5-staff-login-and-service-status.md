---
title: Contract v0.2.5 adds staff login and roles, and builds today's service status
date: 2026-12-16
status: accepted
deciders: Joseph Etse (Scrum Master), for Eric Sunu (contract owner, #7) and Kobina Opei Jr. (frontend, #10) to confirm
issue: "#91, #54"
ai_used: yes
---

# Contract v0.2.5 adds staff login and roles, and builds today's service status

**Accepted on 17 Dec** by Joseph Etse (Scrum Master), for the team: the code and documents on `main` follow it.

## Context

The [freeze decision](2026-11-24-freeze-the-api-contract-at-v0-2.md) asks for a `decisions/` file and a version bump
for any change: 0.2.x for additions that break nobody. Staff login (#91) adds routes and a new answer, and today's
service (#54) was in the contract as a Should with no 403 or 404 listed.

## Decision

Bump `docs/architecture/openapi.yaml` to 0.2.5 with:

- `POST /auth/login` (`LoginInput` in, `LoginResult` out: the token, when it runs out, and the staff user with their
  `StaffRole`), with 401, 422 and 429.
- `POST /auth/logout`, 204.
- A `Forbidden` (403) answer on every staff write, and the role table in `staffToken`.
- `setServiceStatus` built: no longer `x-scope: should`, who may call it, the `status_changed` event's data, today
  only, and 404 for another clinic. The USSD menu's description names the "Doctor in today" or "Doctor away today"
  line.

It is an addition. A client that sends a seeded token sees no change: that token acts as `admin`, which may do every
write.

## Options we rejected

- **0.3.0:** nothing a consumer uses breaks, so the freeze rule says 0.2.x.
- **Leave the 403 out of the contract:** the frontend's generated types and the board would not know the answer exists.

## Consequences

- `frontend/src/api/schema.d.ts` is regenerated from the new file (`npm run gen:api`).
- The backend's contract test lists the two new routes.

## AI use

Claude Code wrote the contract changes and this record. Joseph asked for the login and the version bump; Eric and
Kobina have not yet reviewed it.
