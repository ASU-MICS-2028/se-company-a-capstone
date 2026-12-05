---
title: Experiment harness: Playwright drives the board, Toxiproxy breaks its link
date: 2026-12-05
owner: Kobina Opei Jr.
contributors: none
issue: "#13"
pr: "#96"
ai_used: yes
---

# Experiment harness: Playwright drives the board, Toxiproxy breaks its link

## What changed

- `frontend/e2e/`: a new npm package with the harness for the offline board experiment. Playwright taps the real board build by button name and keeps a tap log (`key,action,ticket_id,occurred_at`) for the oracle checks. Toxiproxy sits between the board and the API and breaks the link four ways: clean cut, lost replies, flapping, and measured MTN/Telecel conditions from the probe CSV (#94).
- The core grid (16 cells × 25 runs) with a seeded nurse script and a no-outage reference run. It skips itself, naming what is missing, until the backend and #18 are in.
- `toxiproxy/compose.yaml`: board → `localhost:18000` → API `:8000`.
- A decision file on how the harness works, and a learning: Vitest picks up Playwright files, so ours end in `.pw.ts`.

## Why

The experiment plan (PR #92) gives Kobina the Playwright harness, the Toxiproxy wiring and the ablation settings, for the runs on Fri 11 Dec.

## Who did what

| Person | Part |
|---|---|
| Kobina Opei Jr. | Owns the harness; ran the tests |

## AI use

| Part of the change | Tool | What the AI did | What a person checked or changed |
|---|---|---|---|
| `frontend/e2e/` harness, tests and Toxiproxy compose file | Claude Code | Wrote the harness, the 20 unit tests and the smoke tests; ran them on `main`'s board and on the offline board branch (#84); fixed a bug the tests found (an empty round-trip time read as 0 ms) | Kobina ran the tests themself |
| Decision and learning files | Claude Code | Wrote them from the choices made while building | Kobina ran the tests themself |

## How to check it

From `frontend/e2e/`, after `npm ci` in `frontend/` and in `frontend/e2e/`:

```bash
npm run test:unit    # 20 passed
npm run test:smoke   # 2 passed, 1 skipped on main (no outbox until #78)
npm run test:experiment   # skipped, with the reason listed
```
