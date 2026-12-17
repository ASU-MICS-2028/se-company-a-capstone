---
title: The board says it is offline at once, and who called each patient
date: 2026-12-17
owner: Joseph Etse
contributors: none
issue: "#30"
pr: "#175"
ai_used: yes
---

# The board says it is offline at once, and who called each patient

## What changed

- **Offline at once.** The board now refreshes when the browser reports the connection has gone, as it already did when the connection came back. The refresh fails straight away, so "Offline since ..." shows at once instead of at the next 15-second refresh. In the simulated-users run the notice came 9.9 to 14.6 s late. A link that stalls without the browser noticing still takes up to the 10 s request limit plus the next refresh; that limit was set from our MTN probe (#124) and is unchanged, so one slow reply doesn't flip the board offline.
- **Who called each patient.** A patient at a desk now shows "Called by <name>" under their status, from the newest `called` event the board already holds. No API change: events already carry `actorId`.
- **One account per person.** `python -m app.seed account <clinic> <username> <role> "<Display name>"` makes one person's own login. `deploy/README.md` and `backend/README.md` now say to give each member of staff their own, since on a shared `nurse` login "Called by" names the same account for both rooms.
- The outbox and replay rules (decisions of 30 Nov and 1 Dec) are unchanged: the board already kept every tap from the first failed request.

## Why

Issues 3 and 5 of the simulated-users run (PR #174, `experiment/simulated-users/README.md`): the nurse learned late that the board was offline, and two rooms on one shared login couldn't tell whose patient was whose.

## Who did what

| Person | Part |
|---|---|
| Joseph Etse | Asked for the fixes from the simulated run |

## AI use

| Part of the change | Tool | What the AI did |
|---|---|---|
| Offline event, "Called by" and the two tests | Claude Code | Traced how the board notices a lost connection, wrote the change and the tests |
| `account` seed command and the README lines | Claude Code | Wrote them and tried the command on a test database |
| This note | Claude Code | Wrote it |

## How to check it

- `cd frontend && NODE_OPTIONS=--no-experimental-webstorage npx vitest run src/staff/__tests__/OfflineBoard.test.tsx`: the tests "says it is offline as soon as the browser loses the connection" and "says who called each patient at a desk" pass.
- On the board, tick Offline in DevTools: the offline bar shows at once. Call a patient: the row says "Called by" and your login.
