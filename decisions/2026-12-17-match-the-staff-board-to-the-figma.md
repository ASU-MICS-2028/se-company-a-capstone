---
title: Match the staff board to Liza's Figma, and give phones their own layout
date: 2026-12-17
status: accepted
deciders: Joseph Etse
issue: "#6"
supersedes: 2026-12-16-finish-direction-a-with-the-unvibe-house-rules (staff board only)
ai_used: yes
---

# Match the staff board to Liza's Figma, and give phones their own layout

**Accepted on 17 Dec** by Joseph Etse (Scrum Master), for the team: the code and documents on `main` follow it.

## Context

The flat finish (decision of 16 Dec, still proposed) made the live board look different from the Figma board the team agreed on ("Staff · Board · online", node 69:2433). Side by side, the live board had a flat sidebar, plain white cards, a plain dropdown, and an Action column that was cut off on a 1270 px laptop. On a phone, the sidebar took the top of the screen and the table needed sideways scrolling.

## Decision

For the staff board and sign-in page, follow the Figma:

- the gradient sidebar, the page wash and the halftone dots
- frosted cards with soft maroon shadows
- gradient row buttons and the gold "Call next patient"
- Poppins for text and JetBrains Mono for codes, times and phones, bundled with the app so they work offline
- the Figma icons (queue, tick, alert, chevron) and column widths

The Channel dropdown keeps the native select, so phones still open their own picker, but it is styled like the other fields and uses the Figma chevron.

Under 1380 px the side cards go below the queue. Under 1024 px the sidebar becomes a top bar. Under 900 px each patient is a card with 56 px buttons that fill the row, and the filter chips scroll sideways.

These parts of the flat finish stay:

- ink text on gold (7.7:1), never white
- a lighter gold (#f5cd6a, 6.1:1) for the small count on the selected chip, where the Figma's brand gold would be 4.1:1
- 44 px or larger for every tap target on phones
- the patient pages are not touched

## Options we rejected

- Keep the flat finish. It is the opposite of the design the team signed off, and it is what the user test sheets show.
- Only fix the clipped column and the phone layout. The board would still not match the Figma.

## Consequences

- On desktop, the filter chips (36 px) and row buttons (40 px) follow the Figma, so they are under the 44 px in the 16 Dec decision. They are still above the WCAG 2.2 AA minimum of 24 px.
- Frosted panels need `backdrop-filter`. On browsers without it, the cards show as plain see-through white, which still reads.
- The 16 Dec decision still applies to the patient pages.

## AI use

Claude Code (Opus 5.5) read the Figma frame through the Figma connector, wrote the CSS and the phone layout, and checked screenshots at 1440, 1270 and 390 px. Joseph chose the full visual match out of three options.
