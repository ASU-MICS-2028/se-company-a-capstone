---
title: Twɛn can run on the class Coolify server
date: 2026-12-19
owner: Joseph Etse
contributors: none
issue: "#113"
pr: "#201"
ai_used: yes
---

# Twɛn can run on the class Coolify server

## What changed

- `deploy/compose.coolify.yaml` runs the web app, the API, the SMS worker and PostgreSQL on the class Coolify. It publishes no ports, sets a memory limit on each service, and lets Coolify make the passwords.
- `deploy/Caddyfile` can now read the visitor's address from a header when it sits behind another proxy, so the web rate limits still count each visitor separately. It does this only where `TWEN_TRUSTED_PROXIES` is set. The VM doesn't set it, so nothing changes there.
- `backend/app/sms.py` reads the toolkit's address from `USSD_GATEWAY_URL`. Unset, it uses the same address as before.
- `deploy/README.md` has a Coolify section.
- A decision records that the live copy moves from the VM to Coolify.

## Why

The VM costs money every hour it runs, and the class server is already there. See [the decision](../decisions/2026-12-19-the-live-copy-moves-to-the-class-coolify.md).

## Who did what

| Person | Part |
|---|---|
| Joseph Etse | Asked for the move, removed the wrong DNS record, and ran the full visit test on the live address |

## AI use

| Part of the change | Tool | What the AI did |
|---|---|---|
| Compose file, Caddyfile and `sms.py` | Claude Code | Wrote them, tested them, and created and deployed the Coolify app. Also deployed the class toolkit there and registered Twɛn on it |
| Visit test | Claude Code | Wrote the script that Joseph ran on the live address; all 12 checks passed |
| README section, decision and this note | Claude Code | Wrote them |

## How to check it

Open https://se-a-twen.asumics.online/api/health: it shows `{"status":"ok","database":"ok"}`. Then join the queue at https://se-a-twen.asumics.online/join.
