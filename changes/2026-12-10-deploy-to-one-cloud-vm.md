---
title: Docker Compose, Caddy and a runbook to run Twɛn on one cloud VM
date: 2026-12-10
owner: Eric Sunu
contributors: none
issue: "#113"
pr: "#117"
ai_used: yes
---

# Docker Compose, Caddy and a runbook to run Twɛn on one cloud VM

## What changed

- **`deploy/compose.yaml`** runs the whole system on one machine: Caddy, the API, the SMS worker, PostgreSQL 16, and a one-shot `migrate` that runs `alembic upgrade head` before the API and worker start. PostgreSQL and the API publish no port. Secrets come from `deploy/.env`, which git ignores; `deploy/.env.example` lists them with empty values.
- **`deploy/Caddyfile`** serves HTTPS for the name in `TWEN_DOMAIN`, the built board and patient page (any path that is not a file gets `index.html`), and passes `/api/*` to the API with `/api` taken off, as the Vite dev proxy does. `sw.js` and `index.html` are never cached. There is no access log, and its error log shows the USSD path as `/api/gateway/HIDDEN/...`.
- **`deploy/web.Dockerfile`** builds the frontend with Node 22 and `npm ci`, pointed at `/api`, with no staff token, and copies it into a Caddy image. **`backend/Dockerfile`** runs the API, the worker and the migrations as a user with no rights. A whitelist **`.dockerignore`** lets only the app's files into the images.
- **Rate limits stay per patient behind Caddy:** the Compose network has a fixed subnet, and uvicorn believes `X-Forwarded-For` only from it (`FORWARDED_ALLOW_IPS`).
- **The staff token reaches the board by a link**, `/staff#token=...`, opened once per laptop. `saveTokenFromLink()` in `frontend/src/api/client.ts` saves it and removes it from the address bar ([decision](../decisions/2026-12-10-the-staff-token-reaches-the-board-by-a-link-fragment.md)). Three tests in `frontend/src/api/__tests__/token-link.test.ts`.
- **`deploy/README.md`**, the runbook: create the Azure VM, swap, Docker, settings, start, seed, the board link, USSD, nightly backups and a restore, logs and updates.
- **Two learnings:** [Caddy's error log prints the path](../learnings/caddy-error-log-prints-the-path-even-with-the-access-log-off.md), and [behind a proxy, the rate limit counts the proxy's address](../learnings/behind-a-proxy-the-rate-limit-counts-the-address-the-proxy-reports.md).

## Why

The lecturer wants the final demo (18 Dec) on cloud hosting, not localhost ([#113](https://github.com/ASU-MICS-2028/se-company-a-capstone/issues/113)). The [hosting decision](../decisions/2026-11-24-dev-tunnel-and-an-always-on-free-demo-host.md) chose one VM with Docker Compose, and its Azure for Students fallback applies because nobody opened Oracle by 30 Nov.

One difference from that decision: it planned a certificate for the VM's bare IP address first and a hostname second. The runbook puts the hostname first (Azure's free DNS name label, then sslip.io), because Caddy gets a normal certificate for a name with no extra settings. The IP-address route is not set up.

## Who did what

| Person | Part |
|---|---|
| Eric Sunu | Owns #113 and the deployment; set the brief; creates the VM and follows the runbook |

## AI use

| Part of the change | Tool | What the AI did |
|---|---|---|
| Compose file, Caddyfile, both Dockerfiles, `.dockerignore`, env example | Claude Code | Wrote them from the hosting decision and Eric's brief; ran the stack locally and checked each part (below) |
| Token link in `client.ts`, its tests and the decision | Claude Code | Wrote the function, three tests and the decision record |
| Caddy error-log filter | Claude Code | Found in a local test that Caddy's error log printed the gateway secret when the API was down, and added the filter |
| Runbook | Claude Code | Wrote it; tested the backup and restore commands locally. The Azure steps have not been followed yet |
| Shared USSD code's secret (14 Dec) | Claude Code | Passed `USSD_GATEWAY_SECRET` to the API, added it to the env example and the runbook, and checked it with `docker compose config` |
| Learnings | Claude Code | Wrote both from what the local tests showed |

## How to check it

On a laptop with Docker, from `deploy/`, follow "Try it on a laptop first" in `deploy/README.md` (ports 8080 and 8443, domain `localhost`). Then:

- `curl -k https://localhost:8443/api/health` gives `{"status":"ok","database":"ok"}`, and `/staff` and `/join` give the app's HTML.
- Seed a staff user (step 5): a web join, a three-screen USSD session and a call-next with the token all work through `https://localhost:8443/api`; call-next without the token gives 401.
- `docker inspect -f '{{json .HostConfig.PortBindings}}' twen-local-db-1` gives `{}`.
- From `frontend/`: `npm test` passes, including `token-link.test.ts`.

Checked on 10 Dec on a Mac (OrbStack): all of the above, the canary token from a stray `frontend/.env.local` absent from the image, no secret, token or phone number in any container log, a spoofed `X-Forwarded-For` ignored by Caddy, separate rate-limit buckets for two different clients, the board opened from a `#token=` link calling the next patient, migrations re-run on a second `up`, and a backup restored into an empty database. Not checked: the service worker on the deployed board (the test browser could not run any service worker), a restart of the VM, and anything on Azure itself.
