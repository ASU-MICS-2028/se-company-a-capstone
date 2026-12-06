---
title: The staff board opens with no internet after a reload
date: 2026-12-05
owner: Kobina Opei Jr.
contributors: none
issue: "#10"
pr: "#83"
ai_used: yes
---

# The staff board opens with no internet after a reload

## What changed

- The app registers a service worker (`frontend/public/sw.js`) in production builds. It keeps a copy of the page and its scripts and styles on the laptop.
- Pages load from the network first and fall back to the saved copy when there is no connection. Scripts, styles and the icon load from the saved copy first, because their file names change with every build.
- With step 1 (#78), the board then shows the last queue saved on the laptop and keeps saving taps, even after a reload or a restart with no internet.

## Why

Staff face power or internet cuts every week ([F11](../docs/ux/research/findings.md)). Step 1 kept the board working while the page stayed open; a reload during an outage still showed a browser error. Decision PR #77, point 1, asks for the app itself to open offline.

## Who did what

| Person | Part |
|---|---|
| Kobina Opei Jr. | Chose to ship it as its own PR stacked on #78, reviewed the change |

## AI use

| Part of the change | Tool | What the AI did | What a person checked or changed |
|---|---|---|---|
| Service worker, its registration and tests | Claude Code | Wrote `public/sw.js`, `src/offline/registerServiceWorker.ts`, 2 tests and this file; tried it in Chromium: loaded the board, switched the network off, reloaded, and the board opened with the saved queue | Kobina read the summaries |

## How to check it

1. In `frontend/`: `npm ci`, then `npm test`. All 177 tests should pass (1 skipped until contract v0.2.1 is on `main`).
2. `npm run build`, then `npm run preview`, and open `/staff` once with the connection on.
3. In the browser's developer tools, Network tab, tick "Offline", then reload: the board opens with the last queue and the red offline bar.
