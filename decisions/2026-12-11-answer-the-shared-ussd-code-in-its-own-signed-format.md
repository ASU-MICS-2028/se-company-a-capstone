---
title: Answer the class's shared USSD code in its own signed format, and save nothing for simulator sessions
date: 2026-12-11
status: accepted
deciders: Joseph Etse (#120); Eric Sunu, USSD owner, to accept in the pull request
issue: "#120"
ai_used: yes
---

# Answer the class's shared USSD code in its own signed format, and save nothing for simulator sessions

**Accepted on 17 Dec** by Joseph Etse (Scrum Master), for the team: the code and documents on `main` follow it.

## Context

Nobody on the team opened an Africa's Talking account, so no real phone has reached the USSD menu (#53, PR #105). Another group in the class runs a live Nalo short code, `*920*260#`, and a gateway in front of it (https://ussd.mesorablocks.online) that forwards each team's sessions to that team's endpoint. Joseph chose to use it on 10 Dec (#120).

The gateway accepts three formats: its own JSON, Africa's Talking's form, and Nalo's. Two facts decide which one we use:

- **Its web simulator lets anyone type any phone number.** It marks those sessions `simulated: true` in its own format and asks apps to cause no real side effects. Our join makes a ticket, and the worker then texts that number through Nalo. A made-up number may belong to a stranger (the same risk fixed in the demo script by PR #119).
- **It signs every request** with HMAC-SHA256 and a per-app secret. Our Africa's Talking route checks a secret in the URL path instead.

## Decision

- **A new route, `POST /ussd/shared`, in the gateway's own JSON format** (contract v0.2.4). It reuses the existing menu: `path` joined by `*` is the old `text`, and `CON`/`END` become `end: false`/`true`. No screen or rule changes.
- **Every request must carry a valid signature**, keyed with `USSD_GATEWAY_SECRET`, at most 300 seconds old. Otherwise 401. With no secret configured, every request is refused.
- **Simulator sessions save nothing.** They see the menus; joining and cancelling end at "This is the simulator, so nothing was saved", and "check my ticket" finds nothing. A real phone is never `simulated`, so the final demo can show a real dial and a real text to a team phone.
- **The Africa's Talking route stays** as it is, for `scripts/ussd.sh` and in case the team ever gets its own account.

## Options we rejected

- **Register the existing Africa's Talking route as is:** no code, but the gateway's docs don't say the simulator flag reaches that format, and the route couldn't read it anyway. Any simulator join would text a typed number.
- **Let simulator sessions make tickets without a phone:** the board would show them, but anyone with our app ID could fill the live queue from a web page with no rate limit.
- **An Africa's Talking account of our own:** the team has none, and a short code takes longer than the days left before 18 Dec.

## Consequences

- The gateway needs a public HTTPS address, so this waits for the VM (#113), or a `cloudflared` tunnel for a first test. The URL to register is `https://<domain>/api/ussd/shared`.
- `USSD_GATEWAY_SECRET` is shown once, at registration. It goes into the server's environment only (`deploy/.env` once #117 merges), never the repository.
- The gateway allows 4 seconds per reply. A join is one transaction on our side, well inside that.
- Session ids get a `shared:` prefix in the idempotency key, so they can never meet an Africa's Talking session id.

## AI use

Claude Code wrote the route, its tests, the contract entry and this record on 11 Dec, from the gateway's published docs and Joseph's choice in #120.
