---
title: Board requests give up after 10 seconds instead of waiting for good
date: 2026-12-13
owner: Joseph
contributors: none
issue: "#124"
pr: "#126"
ai_used: yes
---

# Board requests give up after 10 seconds instead of waiting for good

## What changed

Every request from the app's HTTP client (`frontend/src/api/http.ts`) now has a 10-second limit (`REQUEST_TIMEOUT_MS`). A request with no answer in that time fails the same way as a lost connection (a `TypeError`). On the staff board the tap stays in the outbox with its idempotency key, the board shows offline, the buttons work again, and the tap is resent later with the same key.

## Why

Issue #124, found in the offline-board experiment (#13). With no limit, one request that never got an answer kept the board's buttons disabled and stopped the outbox. A weak mobile link can stall like that without dropping.

## Who did what

| Person | Part |
|---|---|
| Joseph | Asked for the fix |

## AI use

| Part of the change | Tool | What the AI did |
|---|---|---|
| Timeout in `http.ts` | Claude Code | Wrote the change and the comment on why 10 s |
| Tests | Claude Code | Wrote three tests with a fetch that never answers (HTTP client and offline outbox) |

## How to check it

```
cd frontend && npx vitest run src/api src/offline && npm run typecheck && npm run lint
```

The three tests marked #124 pass. On `main` without this change, they fail (two time out after 5 s).
