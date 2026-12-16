---
title: Built Liza's hi-fi design, the Frosted clinic look, with the ticket summary and progress
date: 2026-12-16
owner: Joseph Etse
contributors: Liza Aikins (design)
issue: "#6"
pr: "#  - Event subscriptions are in preview and may not be enabled for your account."
ai_used: yes
---

# Built Liza's hi-fi design, the Frosted clinic look, with the ticket summary and progress

## What changed

The patient pages and the staff board now use Liza's hi-fi design (Direction A, "Frosted clinic", finished 10 Dec on the Figma page "04 Develop · hi-fi prototype").

- Colours and fonts. `tokens.css` now holds the Figma "Nyansapo brand" colours (maroon #8A1C2B, gold #E0A21B, ink, surface, muted, line) and corners (12, 20, 28 and pill). The old navy, ember and teal look is gone. Fonts are Jost (headings, wordmark, the big ticket number and times), Poppins (text) and JetBrains Mono (codes in the table, times, phones). They are still bundled with the app, so nothing is loaded from Google. Plus Jakarta Sans and Instrument Serif are removed.
- Look. Frosted white panels over a page that fades from maroon at the top to gold at the bottom, halftone dots on the patient pages, and pill buttons.
- Ticket page. A maroon summary card shows "Expected at the desk" (the range from the API, or "Not known yet"), "Your travel time" and "Texts go to". A four-step bar shows Booked, Leave home, Checked in and At the desk. The place in line now reads "7th in line today". The "Leave home around" card has a gold "Plan ahead" chip. "It's your turn" is gold on deep maroon, and "missed" has a maroon border.
- Staff board. Maroon sidebar and call card, a gold "Call next patient", pill buttons, a gold highlight on the patient at the desk, and "This laptop" now sits in the right column under "Logged today".
- Prescriber in today. A read-only label at the top right of the board. It comes from the clinic's service status in the API, and says "Prescriber away today" when the status says so. There is no Change button: Today's service (FR26) is not built.

The words on every screen are the same as before, apart from "in line today".

## Why

Liza finished the hi-fi design on 10 Dec (#6), and the team wants it on screen for the demo on 18 Dec. The design note says Kobina's code is restyled to match, and keeps the same content.

## Who did what

| Person | Part |
|---|---|
| Liza Aikins | The hi-fi design in Figma |
| Joseph Etse | Asked for the build and reviews it |

## AI use

| Part of the change | Tool | What the AI did |
|---|---|---|
| Reading the design | Claude Code (Figma MCP) | Read the colours, fonts, sizes and words from the Figma frames (read only, nothing in Figma was changed) |
| Code | Claude Code | Wrote the new tokens, CSS, the ticket summary card and progress bar, and moved the front desk switch |
| Contrast | Claude Code | Worked out the WCAG contrast of each colour pair and chose the text colours on gold and maroon |
| Checks | Claude Code | Ran the type check, lint and unit tests, and took screenshots of the running app to compare with the frames |

## How to check it

```
cd frontend
npm ci
npx tsc -b && npx eslint . && npx vitest run
npm run dev
```

Open `/join`, join with any travel time, and check the ticket page against the Figma frame "Web · Ticket · leave home around". Open `/staff` and compare with "Staff · Board · online". With no backend the app uses the mock data.

On Node 26, run the tests with `NODE_OPTIONS=--no-experimental-webstorage`. Without it, 13 tests that use `localStorage` fail on `main` too.
