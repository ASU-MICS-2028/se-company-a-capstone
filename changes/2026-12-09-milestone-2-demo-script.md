---
title: Milestone 2 demo script, and a local USSD helper
date: 2026-12-09
owner: Joseph Etse
contributors: none
issue: "#16"
pr: "#109"
ai_used: yes
---

# Milestone 2 demo script, and a local USSD helper

## What changed

- `docs/scrum/milestone-2-demo-script.md`: the 10 Dec demo in six steps (web join, USSD join, board, "come now" text, network cut, documents), each with what to do, one line to say, and a fallback. It also has the setup checklist, proposed roles, numbers for questions, and likely questions.
- `scripts/ussd.sh`: plays one USSD screen against the local backend, so the demo shows USSD without an Africa's Talking account.
- `scripts/demo.sh`: loads `backend/.env` (git-ignored: the SMS key lives there) and makes a gateway secret for the session if none is set, so the USSD callback works locally.

## Why

Sprint 4 item 12: the script for tonight's rehearsal. No team member has an Africa's Talking account yet, so the USSD steps run from a terminal.

## Who did what

| Person | Part |
|---|---|
| Joseph Etse | Demo script and rehearsal (#16, Sprint 4 item 12) |

## AI use

| Part of the change | Tool | What the AI did |
|---|---|---|
| Demo script, `ussd.sh`, `demo.sh` change | Claude Code | Wrote the script from the Sprint 4 backlog's demo table, the app's on-screen labels and the docs. Played a USSD join, check and cancel against a local backend, and confirmed that a check-in after a USSD cancel comes back as `ticket-conflict` (409), which step 5 relies on |

## How to check it

Run `scripts/demo.sh`, then in another terminal `scripts/ussd.sh s1 ""`. It prints the USSD menu.
