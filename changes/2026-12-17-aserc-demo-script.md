---
title: A five-minute ASERC demo script on the live VM
date: 2026-12-17
owner: Joseph Etse
contributors: none
issue: "#16"
pr: "#172"
ai_used: yes
---

# A five-minute ASERC demo script on the live VM

## What changed

- New `docs/presentation/aserc-demo-script.md`: who does what, the checks 30 minutes before, five timed steps (USSD join on a real phone, the board, the "come now" text, a network cut with a clash, the close), a fallback for each, and what the backup recording should show.
- `scripts/ussd.sh` takes an optional `TWEN_URL`, so the same fallback can reach the deployed VM. Without it, it still talks to the local stack.
- Plan 16's log notes the draft. No box is ticked: the backup recording and the practice run are still to do.

## Why

Plan 16 asks for a demo script plus a recorded backup (#16), and #120's last box asks that the demo use a real phone on `*920*260#` with `scripts/ussd.sh` as the fallback.

## Who did what

| Person | Part |
|---|---|
| Joseph Etse | Asked for the script; owns the phone part of the demo |

## AI use

| Part of the change | Tool | What the AI did |
|---|---|---|
| Demo script, the `ussd.sh` option and this note | Claude Code | Wrote them from the Milestone 2 script, the USSD menu in `backend/app/ussd_api.py` and the 17 Dec tests on the VM |

## How to check it

Read the script against the live site. With the team's own number: `TWEN_URL=https://<domain>/api PHONE=<team phone> TWEN_GATEWAY_SECRET=<from deploy/.env> scripts/ussd.sh t1 ""` shows the Twɛn menu.
