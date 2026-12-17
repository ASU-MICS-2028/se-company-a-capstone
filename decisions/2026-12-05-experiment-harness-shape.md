---
title: How the experiment harness drives the board and breaks the network
date: 2026-12-05
status: accepted
deciders: Kobina Opei Jr., for the team (review in the harness PR)
issue: "#13"
ai_used: yes
---

# How the experiment harness drives the board and breaks the network

**Accepted on 17 Dec** by Joseph Etse (Scrum Master), for the team: the code and documents on `main` follow it.

## Context

The experiment plan (PR #92) gives Kobina the Playwright harness, the Toxiproxy wiring and the ablation settings. A few choices in how they work affect what the results mean, so they are written down here.

## Decision

1. **The harness is its own npm package in `frontend/e2e/`**, with its own `package.json`. It never edits `frontend/package.json`, which the open offline board PRs also change.
2. **The tap log is read from the board's IndexedDB outbox writes**, through a script Playwright injects before the board loads. The board gets no test-only hooks, so the board under test is the board that ships.
3. **"Lost replies" is Toxiproxy's `reset_peer` toxic on the reply stream, with timeout 0.** The request reaches the API and the API acts; the connection is reset when the first byte of the reply comes back.
4. **"Clean cut" disables the proxy**, which closes open connections and refuses new ones. **Flapping** toggles it every 20 s. **Measured conditions** replay the probe CSV (#94) one 10-s row at a time: a failed row takes the link down, a working one sets its round-trip time as latency, half each way.
5. **The harness also keeps its own list of intended taps.** A tap that never reaches the outbox counts as lost.
6. **Each run has a seed.** The no-outage reference run uses the same seed, so it makes the same choices on the same starting queue.

## Options we rejected

- **Playwright's `setOffline`** instead of Toxiproxy. It is a browser flag: it can't lose a reply after the API has acted, which is the failure idempotency keys exist for. It is still used in the smoke test, which has no backend.
- **A test hook in the board** (`window.__twen`) for the tap log. Simpler, but then the board we test is not the board that ships.

## Consequences

- The board's HTTP client (#18) calls `/api` on its own server, which passes it on to `TWEN_API_TARGET`. The harness sets that to Toxiproxy. The browser then sees a cut as a 502 from that server rather than a dropped connection; the board treats both as "try later", and the paper says where the fault sits.
- If the board renames its IndexedDB store (`twen-staff-board`, store `board`, key `outbox`), the tap log breaks. The smoke test catches that.

## AI use

Claude Code proposed these choices and wrote this file while building the harness.
