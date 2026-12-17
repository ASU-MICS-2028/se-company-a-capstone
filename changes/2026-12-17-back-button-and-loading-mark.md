---
title: A Back button on every page, and a Twɛn loading mark
date: 2026-12-17
owner: Joseph Etse
contributors: none
issue: "#6"
pr: "#163"
ai_used: yes
---

# A Back button on every page, and a Twɛn loading mark

## What changed

- **Back:** every page except the start page has a Back button. It is in the patient header, at the top of the staff sidebar, and above the sign-in card. It goes to the page before in the app. If the page was opened straight from a link, such as a text or a bookmark, it goes to the start page instead of leaving the app.
- **Loading:** a short line of dots steps forward every 0.8 s. The dot at the front turns gold, as if it is being called, and leaves. It shows:
  - in a splash while the app first loads (in `index.html`, so it appears before any script runs)
  - while the queue or a ticket loads
  - inside the "Get my ticket" and "Sign in" buttons while they wait
  - It stays still for people who turn off motion in their phone settings.

## Why

The iPhone and Android apps have no browser back button, so there was no way to go back. Loading showed only a line of text.

## Who did what

| Person | Part |
|---|---|
| Joseph Etse | Asked for both, checked the screenshots |

## AI use

| Part of the change | Tool | What the AI did |
|---|---|---|
| `lib/BackButton.tsx`, `lib/Loader.tsx`, `lib/nav.css`, the splash in `index.html` | Claude Code (Opus 5.5) | Designed and wrote the Back button and the loading mark, and put them on the pages |
| Tests | Claude Code (Opus 5.5) | Added two Back button tests, and the Back step in two keyboard tests |

## How to check it

1. `cd frontend && npm run dev`. Open `/`, go to the patient page, then press Back: you are on the start page again.
2. Open `/staff` directly and press Back: it goes to `/`.
3. Reload `/staff`: the dots show while the queue loads.
4. `npm test` passes. On Node 26, run `NODE_OPTIONS=--no-experimental-webstorage npm test`.
