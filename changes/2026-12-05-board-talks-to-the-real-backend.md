---
title: The staff board and patient page talk to the real backend
date: 2026-12-05
owner: Kobina Opei Jr.
contributors: none
issue: "#18"
pr: "#<PR number, once open>"
ai_used: yes
---

# The staff board and patient page talk to the real backend

## What changed

- `frontend/src/api/http.ts`: the real backend client. It has the same methods as the mock and sends the staff token, `Idempotency-Key` and `occurredAt` as contract v0.2.1 says. A backend error comes back as the same `ApiError` as from the mock; no connection comes back as fetch's own `TypeError`, which the offline board already reads as "offline".
- `frontend/src/api/client.ts`: uses the real backend when `VITE_API_BASE_URL` is set, the mock when not.
- `frontend/vite.config.ts`: `/api` is passed on to the backend, so the browser needs no CORS.
- `scripts/demo.sh`: one command starts the database, the backend (with a seeded staff token) and the app. `--test` runs the integration tests instead.
- `frontend/src/api/__tests__/backend.integration.test.ts`: 9 tests of the real client against the real backend and database. `.github/workflows/integration.yml` runs them in CI once the backend's endpoints are on the branch.
- A learning: [run the board against the real backend early](../learnings/run-the-board-against-the-real-backend-early.md).

## Why

Issue #18: the core story must run end to end on one machine with one command, with integration tests in CI. The demo and the paper's experiment (#92) depend on it.

## Who did what

| Person | Part |
|---|---|
| Kobina Opei Jr. | Owns #18; asked for it and checked it (below) |

## AI use

| Part of the change | Tool | What the AI did | What a person checked or changed |
|---|---|---|---|
| HTTP client, switch, proxy, demo script, CI workflow, tests, learning | Claude Code | Wrote the code, 12 unit tests and 9 integration tests, and this file; ran the board and patient page in Chromium against the real backend (join, check in, call, done, backend stopped and restarted) and found the online walk-in gap | Kobina opened the screenshots of the board and patient page on the real backend (5 Dec) |

## How to check it

1. In `frontend/`: `npm test`. The unit tests pass; the 9 integration tests show as skipped.
2. With the backend endpoints present (today: the branch of PR #95), from the repo root: `scripts/demo.sh --test`. You should see `9 passed`.
3. `scripts/demo.sh`, then open http://localhost:5173/join, get a ticket, and open http://localhost:5173/staff in another tab: the ticket is there. Check in, call next, mark done; the patient page then says "You've been seen".
4. Known gap: "New walk-in" while online answers "send id and code together" until the backend accepts the board's own `id` alone (see the PR).
