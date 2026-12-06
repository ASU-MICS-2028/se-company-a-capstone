---
title: The front desk can issue walk-in tickets offline, numbered B-901 to B-999
date: 2026-12-05
owner: Kobina Opei Jr.
contributors: none
issue: "#10"
pr: "#84"
ai_used: yes
---

# The front desk can issue walk-in tickets offline, numbered B-901 to B-999

## What changed

- A "New walk-in" button next to "Call next patient" opens a short form: phone (optional), language, and whether the patient will wait away from the clinic (then a phone and travel time are needed).
- Online, the cloud gives the next number. Offline, the board gives the next free number from the reserved block B-901 to B-999, shows it before issuing, and sends the ticket when the connection is back. A replay never issues it twice: the ticket carries its own id.
- Only the laptop with "This is the front desk" switched on (added in #78) gives out offline numbers, so two laptops never give the same one. Any other laptop says "Offline, only the front desk's laptop can issue walk-in numbers. Send the patient there."
- The local copy keeps masked phone numbers only. A refused walk-in is listed without the full number.
- The mock follows contract v0.2.1 (#80) for desk tickets: a replay of the same id answers 200, a number in use is 409 `urn:twen:problem:code-taken`, a phone already in the queue names its ticket, and a walk-in dated before today is 409 `urn:twen:problem:day-closed`.

## Why

Walk-ins keep arriving during an outage. Decision PR #77, point 5, reserves B-901 to B-999 for offline tickets, and Kobina chose that only the front-desk board issues them.

## Who did what

| Person | Part |
|---|---|
| Kobina Opei Jr. | Chose that only the front-desk board issues offline numbers, and the one-time "This is the front desk" switch; reviewed the change |

## AI use

| Part of the change | Tool | What the AI did | What a person checked or changed |
|---|---|---|---|
| Walk-in form, offline numbering, mock desk tickets and tests | Claude Code | Wrote the walk-in dialog, the `create` command, offline numbering, the mock's desk-ticket rules, 19 new tests and this file; tried it in Chromium online and offline | Kobina read the summaries |

## How to check it

1. In `frontend/`: `npm ci`, then `npm test`. All 196 tests should pass (1 skipped until contract v0.2.1 is on `main`).
2. `npm run dev`, open `/staff`, tick "This is the front desk" at the bottom of the board.
3. In developer tools, Network tab, tick "Offline", check in one patient, then tap "New walk-in": the form says the ticket will be B-901. Issue it, untick "Offline", and the bar says the changes were sent.
