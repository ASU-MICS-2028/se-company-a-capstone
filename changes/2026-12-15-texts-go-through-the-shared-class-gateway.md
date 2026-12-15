---
title: The "come now" texts go through the class's shared gateway
date: 2026-12-15
owner: Joseph Etse
contributors: none
issue: "#120"
pr: "#<PR number, once open>"
ai_used: yes
---

# The "come now" texts go through the class's shared gateway

## What changed

`backend/app/sms.py` now sends each text through the gateway that already serves `*920*260#` (https://kit.mesorablocks.online), with our app ID and secret. The Nalo key and sender ID are no longer used. `deploy/compose.yaml` gives the worker `USSD_GATEWAY_APP_ID` and `USSD_GATEWAY_SECRET` in place of the Nalo settings, and the READMEs and `deploy/.env.example` say so. The old gateway address (ussd.mesorablocks.online) is updated to the new one everywhere.

## Why

One set of credentials for USSD and SMS, both through the class gateway. [Decision](../decisions/2026-12-15-send-texts-through-the-shared-class-gateway.md).

## Who did what

| Person | Part |
|---|---|
| Joseph Etse | Asked for the switch |

## AI use

| Part of the change | Tool | What the AI did |
|---|---|---|
| `sms.py`, `test_sms.py`, docs, decision | Claude Code | Rewrote the sender for the gateway's SMS API, rewrote its tests, updated the settings and docs, and wrote the decision |

## How to check it

`cd backend && pytest tests/test_sms.py tests/test_worker.py`: the sender tests fake the network, so no text is sent. For a real text, set both settings on the server after SMS is switched on, then let a ticket reach its turn.
