---
issue: 113
title: Deploy Twɛn to one cloud VM for the final demo (18 Dec)
workstream: backend
owner: Eric Sunu
status: in-progress
milestone: M3 Final and ASERC
depends_on: none
---

# Deploy Twɛn to one cloud VM for the final demo (18 Dec)

## Goal

The final demo runs on a public HTTPS address, not localhost, as the lecturer asked ([deployed, not localhost](../knowledge/capstone-must-be-fully-functional-and-deployed.md)). One VM runs Caddy, the API, the SMS worker and PostgreSQL 16 with Docker Compose, as [the hosting decision](../decisions/2026-11-24-dev-tunnel-and-an-always-on-free-demo-host.md) says. Nobody opened Oracle by 30 Nov, so its fallback applies: an Azure for Students VM.

## Done when

- [x] A Compose file for the VM runs Caddy (HTTPS, serves the built board and patient page), the API, the outbox worker and PostgreSQL 16, which publishes no port.
- [x] It runs locally first, end to end: join on the web, USSD through the helper, the board calls next. (On 10 Dec, through Caddy: the web join by curl to `/api`; USSD by curl with the helper's form fields, because `scripts/ussd.sh` points at `localhost:8000`; and "Call next patient" clicked on the real board in a browser, served over `http://localhost:8080` after opening it with a `#token=` link.)
- [x] No secret in the repo or in the built JavaScript. The staff token reaches the board without being baked into the bundle.
- [x] A short runbook: create the VM, open ports 22, 80 and 443, copy the env file, start, seed a staff user, back up. (Written in `deploy/README.md`; not yet followed on Azure.)
- [x] The system runs on the VM at a public HTTPS address. (16 Dec: on Google Cloud, not Azure: VM `twen-demo` in project `agroconnect-highlanders`, https://34.155.161.246.sslip.io, Let's Encrypt certificate, staff accounts seeded, nightly backup in cron.)
- [ ] Optional: a USSD session from the Africa's Talking sandbox simulator reaches the VM. This is the last box of #53, moved here because the VM gives the public address the sandbox needs. Needs an Africa's Talking account.

## Inputs and outputs

- **Uses:** the backend (`backend/`, migrations 0001 to 0004), the frontend (`frontend/`, built with `npm ci`), the hosting decision, and the gateway and rate-limit notes in `backend/README.md`.
- **Produces:** `deploy/` (Compose file, Caddyfile, web image, env example, runbook), `backend/Dockerfile`, `/.dockerignore`, the token link in `frontend/src/api/client.ts`, and [the token decision](../decisions/2026-12-10-the-staff-token-reaches-the-board-by-a-link-fragment.md).

## Steps

1. Images: `backend/Dockerfile` (Python 3.12, a user with no rights) and `deploy/web.Dockerfile` (Node 22 builds the app with no token, Caddy serves it). A whitelist `.dockerignore` keeps `.env`, `.venv` and `node_modules` out.
2. `deploy/compose.yaml`: `db` with no published port, a one-shot `migrate`, `api`, `worker` and `caddy`. Secrets from `deploy/.env`.
3. Rate limits per patient behind Caddy: the network has a fixed subnet, and uvicorn believes `X-Forwarded-For` only from it (`FORWARDED_ALLOW_IPS`).
4. Caddy: HTTPS for `TWEN_DOMAIN`, the app with a fallback to `index.html`, `/api` stripped and passed on, `sw.js` never cached, no access log, and the gateway secret hidden in its error log.
5. The staff token by a `#token=` link, saved to `localStorage` (one function and three tests).
6. Run it all locally on ports 8080 and 8443; then the runbook.
7. Eric creates the VM and follows `deploy/README.md`.

## Out of scope

- Login (#91). The token link stands in until then.
- A second clinic, or more than one API process (the rate limits are counted in one process's memory).
- Delivery reports for texts (#52's follow-up).

## Log

- 2026-12-10: deploy files written and checked locally end to end (PR for #113). The VM steps wait on Eric.
