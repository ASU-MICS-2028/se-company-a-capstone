---
title: The staff board matches the Figma, with a phone layout
date: 2026-12-17
owner: Joseph Etse
contributors: none
issue: "#6"
pr: "#162"
ai_used: yes
---

# The staff board matches the Figma, with a phone layout

## What changed

The staff board and sign-in page now look like Liza's Figma board:

- the gradient sidebar, the page wash and the halftone dots
- frosted cards, gradient buttons and the gold call button
- Poppins and JetBrains Mono
- the Figma icons
- a styled Channel dropdown with the Figma chevron

The Action column no longer gets cut off on a 1270 px laptop, because the side cards move below the queue under 1380 px.

On phones, the sidebar becomes a top bar and each patient becomes a card with large (56 px) buttons. The filter chips scroll sideways, and the Channel picker fills the width.

## Why

The live board did not match the Figma design the team agreed, and it was hard to use on a phone. See the decision `decisions/2026-12-17-match-the-staff-board-to-the-figma.md`.

## Who did what

| Person | Part |
|---|---|
| Joseph Etse | Asked for the match, chose the full visual match, checked the screenshots |
| Liza Aikins | The Figma design it follows |

## AI use

| Part of the change | Tool | What the AI did |
|---|---|---|
| `staff.css`, `StaffLayout.tsx`, `QueuePage.tsx` | Claude Code (Opus 5.5) | Read the Figma frame, wrote the styles, the phone layout and the column classes |
| Decision record | Claude Code (Opus 5.5) | Drafted it from Joseph's choice |
| Visual check | Claude Code (Opus 5.5) | Took and compared screenshots at 1440, 1270 and 390 px |

## How to check it

1. `cd frontend && npm ci && npm run dev`, then open `/staff`.
2. At full width, compare with the Figma frame "Staff · Board · online".
3. Narrow the window to about 1270 px: the side cards drop below the queue and no button is cut off.
4. In device mode at 390 px: there is a top bar, patient cards and 56 px buttons, with no sideways scrolling of the page.
5. `npm test` passes. On Node 26, run `NODE_OPTIONS=--no-experimental-webstorage npm test`, because Node's own localStorage hides jsdom's.
