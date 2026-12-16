---
title: Accessibility list and screen-reader notes
date: 2026-12-16
owner: Liza Aikins
contributors: none
issue: "#6"
pr: "#147"
ai_used: yes
---

# Accessibility list and screen-reader notes

## What changed

- New `docs/ux/accessibility.md` with three parts:
  - a table of needs against design choices: who might struggle (low vision, screen-reader users, colour-blind, easily distracted or ADHD, shaky hands, no smartphone, little English, deaf), what in Twɛn helps them, and whether it is built
  - the WCAG 2.2 AA points we meet, linked to ACC01–ACC10
  - five things still missing
- In Figma, the hi-fi page has a new section, "Accessibility · screen-reader notes". It covers six key screens: join, join with errors, ticket "leave home", ticket "your turn", the staff board and the walk-in dialog. On each, blue numbered badges show the order a screen reader reads the screen, and a card says what it reads out.
- New `docs/ux/accessibility-proposals.md`: five proposals for Kobina and Joseph, with suggested priorities. None is agreed yet: spoken names for masked numbers, getting back to a closed ticket page, a text size button, telling deaf patients it's their turn, and a Twi voice call as future work.
- One learning: masked phone numbers are read out as "star star star".
- Plan #6: the accessibility box is ticked.

## Why

Plan #6 asks for "usability and accessibility considerations listed (WCAG points we meet)". The lecturer's Prosit 1 feedback asked for two things:
- the screen-reader flow and alt text shown in the design itself
- a needs-by-intervention matrix, because disabilities come in combinations

This brings the ideas from our visually impaired and ADHD cafeteria work into Twɛn.

## Who did what

| Person | Part |
|---|---|
| Liza Aikins | Asked for the notes and the table, chose what to include, reviewed every file |

## AI use

| Part of the change | Tool | What the AI did |
|---|---|---|
| `docs/ux/accessibility.md` | Claude Code (Claude Opus 5.5) | Read the frontend code and the course notes, then drafted the table, the WCAG list and the gaps |
| Figma screen-reader notes | Claude Code (Claude Opus 5.5) | Wrote the reading-order notes from the code and added the section with the Figma plugin API |
| `docs/ux/accessibility-proposals.md` | Claude Code (Claude Opus 5.5) | Found the missing ticket link while checking the code, and drafted the five proposals with sizes; Liza chose to propose all five |
| Learning file | Claude Code (Claude Opus 5.5) | Spotted the masked-number problem while writing the notes and drafted the learning |

## How to check it

- Open `docs/ux/accessibility.md` on GitHub. Every link should open, and every ID should be in `docs/requirements/requirements-matrix.md`.
- In Figma, open the hi-fi page and go to the "Accessibility · screen-reader notes" section, below the staff board.
- `python3 scripts/index.py --check` and `python3 -m unittest discover -s tests` pass.
