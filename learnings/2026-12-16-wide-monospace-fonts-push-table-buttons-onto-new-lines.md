---
title: A wider monospace font can push table buttons onto one line each
date: 2026-12-16
owner: Kobina Opei Jr.
tags: [frontend, design, testing]
issue: "#6"
---

# A wider monospace font can push table buttons onto one line each

When we swapped JetBrains Mono for Atkinson Hyperlegible Mono on the staff board, the phone and time columns got wider. The action column shrank, so "Check in" and "Move up" stacked one per line, and "Mark done" broke inside the button. The page was twice as tall.

The fix was two lines of CSS: table codes, phones and times one step smaller (13 px), and `white-space: nowrap` on every button so a label never breaks. Lesson: after changing a font, look at the densest screen at desktop width, not only the phone pages. Unit tests can't see this; only a screenshot does.

Found with Claude Code while applying the Unvibe house rules (decision [2026-12-16-finish-direction-a-with-the-unvibe-house-rules](../decisions/2026-12-16-finish-direction-a-with-the-unvibe-house-rules.md)).
