---
title: Finished the hi-fi look with the Unvibe house rules (flat colour, readable fonts, 44 px targets)
date: 2026-12-16
owner: Kobina Opei Jr.
contributors: Liza Aikins (design this builds on)
issue: "#6"
pr: "#143"
ai_used: yes
---

# Finished the hi-fi look with the Unvibe house rules (flat colour, readable fonts, 44 px targets)

## What changed

Built on top of #138 (Liza's Direction A). Same layout, wording, maroon and gold, and Jost headings. What is different:

- **Flat colour.** No gradients anywhere: the page is flat light grey, buttons and the call card flat maroon, the staff sidebar flat dark maroon, "It's your turn" flat ink, the "when to leave" card pale gold with a gold edge. The halftone dots are gone.
- **No frosted glass or glow.** Panels are plain white with a thin edge. The only shadow left is under dialogs.
- **Fonts.** Atkinson Hyperlegible Next replaces Poppins, and Atkinson Hyperlegible Mono replaces JetBrains Mono. It was made for low-vision readers, so 0/O, 1/l/I and 5/S look different, which matters for ticket codes and phones. Two weights per family. Times and counts line up (`tabular-nums`).
- **Gold used rarely.** Gold stays on "Call next patient", the step you're on, the "when to leave" card and the patient at the desk. The decorative gold dots and the "Plan ahead" chip are removed (the card now starts "Leave home around").
- **Controls.** Every button, chip and select is at least 44 px tall, has hover and pressed colours, and button labels never break. Hover is a 150 ms colour change, and nothing moves when the phone's "reduce motion" is on.
- **Readability.** No text under 12 px; patient text is 16 px. Steps not reached yet on the progress bar are empty rings, so they don't rely on colour. The browser bar colour is now dark maroon, not the old purple.

## Why

Kobina checked #138 against the Unvibe house rules (an AI design kit) and chose to fix what they ban while keeping Liza's design. See [the decision](../decisions/2026-12-16-finish-direction-a-with-the-unvibe-house-rules.md).

## Contrast (calculated, WCAG 2.2)

| Text | On | Ratio |
|---|---|---|
| Ink | white / page | 17.3 / 16.0 |
| Muted | white / page | 6.3 / 5.8 |
| White | maroon / dark maroon | 9.2 / 16.7 |
| Ink / dark maroon | gold | 7.7 / 6.1 |
| Gold (52 px count) | maroon | 4.1 (large text) |
| Gold | ink ("Go to the desk now") | 7.7 |
| Ink / muted | pale gold card | 15.2 / 5.5 |
| Ink / muted | desk row | 15.4 / 5.6 |
| 80% white labels | maroon summary | 6.4 |

## Who did what

| Person | Part |
|---|---|
| Liza Aikins | The Direction A design this builds on (#138) |
| Kobina Opei Jr. | Chose to build on #138, reviewed the audit and screenshots |

## AI use

| Part of the change | Tool | What the AI did |
|---|---|---|
| Audit of #138 against the kit | Claude Code (Opus 5.5) | Read the kit, listed what #138 breaks, proposed three options |
| CSS, fonts, ticket card wording | Claude Code (Opus 5.5) | Wrote the changes and calculated every contrast ratio |
| Checks | Claude Code (Opus 5.5) | Ran type check, lint, build, unit tests; took before/after screenshots at 390 px and 1440 px |

What a person checked: Claude ran the checks (type check, lint, build, unit tests, before/after screenshots at 390 px and 1440 px); Kobina reviewed the results and screenshots.

## How to check it

```
cd frontend && npm ci && npx tsc -b && npx eslint . && npx vite build
NODE_OPTIONS=--no-experimental-webstorage npx vitest run   # 238 passed, 9 skipped
npm run dev
```

Then open `/join`, `/ticket/00000000-0000-4000-8000-000000000012`, `/ticket/00000000-0000-4000-8000-000000000005` and `/staff`, and compare with the #138 branch.
