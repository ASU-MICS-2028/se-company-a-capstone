---
title: Finish Liza's Direction A with the Unvibe house rules, keeping the maroon and gold brand
date: 2026-12-16
status: accepted
deciders: Kobina Opei Jr.
issue: "#6"
ai_used: yes
---

# Finish Liza's Direction A with the Unvibe house rules, keeping the maroon and gold brand

**Accepted on 17 Dec** by Joseph Etse (Scrum Master), for the team: the code and documents on `main` follow it.

## Context

Liza's hi-fi design (Direction A, "Frosted clinic") is in PR #138. Kobina checked it against the Unvibe house rules, a public checklist of signs that a page "looks AI-made" (Koladele Olaitan's AI design kit, 13 Dec 2026). #138 breaks several of them: a gradient page wash and gradient buttons, frosted glass panels, big glow shadows, Poppins (on the kit's list of over-used fonts), decorative halftone dots and dots before labels, a "Plan ahead" label chip, gold used in many places, and buttons and chips under 44 px. Our users read the screens on cheap phones in sun and on a busy desk, so plain, high-contrast screens matter more than effects.

## Decision

Keep Direction A's layout, maroon and gold, Jost headings and wording. Make every surface flat (no gradients, glass or glow), use Atkinson Hyperlegible Next and Mono instead of Poppins and JetBrains Mono, keep gold for "Call next patient", the step you are on, the "when to leave" card and the patient at the desk, and make every tap target at least 44 px with hover, pressed and focus states. Every text colour pair is checked with a calculated contrast ratio.

## Options we rejected

- **Restyle from scratch with the kit:** it would throw away the team's chosen design and clash with #138.
- **Only send the audit to Liza as a list:** slower, and the fixes are small CSS changes Kobina can make and defend.
- **Follow the kit's "cool colours" rule:** maroon and gold are the Nyansapo brand from Figma. The kit itself says the brief wins over its rules.

## Consequences

- This PR must merge after #138. #139 also edits `staff.css`, so whichever merges second has a small conflict to fix.
- Liza should confirm the look still matches her design intent before merge.
- Atkinson's zero has a slash (to tell 0 from O). That is on purpose for ticket codes, but it shows in times too.
- Tokens are still named by colour (`--color-maroon`), not by job (`--accent`) as the kit suggests; renaming them now would touch every file another PR is editing.

## AI use

Claude Code (Opus 5.5) read the kit, audited #138 against it, proposed this option, and wrote the CSS and the contrast numbers. Kobina chose this option out of three.
