---
title: Exported the hi-fi designs from Figma to the repo
date: 2026-12-17
owner: Joseph Etse
contributors: Liza Aikins (the designs)
issue: "#6"
pr: "#<PR number, once open>"
ai_used: yes
---

# Exported the hi-fi designs from Figma to the repo

## What changed

Liza's hi-fi design (Direction A, "Frosted clinic") is now in the repo as images, the same way the low-fi wireframes are.

- `docs/ux/hifi/` holds 39 PNGs exported on 17 Dec from the Figma page "04 Develop · hi-fi prototype": 15 web pages (join and every ticket state), 12 USSD and SMS screens, 11 staff board screens (including the dialogs, offline, sign in and Today's service) and the screen-reader notes from 16 Dec.
- `docs/ux/hi-fi-designs.md` lists each screen with its image, what it shows (from Liza's notes in Figma) and a link to its frame.
- The plan for #6 has its "Low-fi wireframes, then high-fi (Figma)" box ticked, and a Log line.

The images are 1x, flattened on white and cut to 256 colours or fewer so the folder stays under 9 MB. Figma is still the version to edit.

## Why

The last open box in the plan for [#6](https://github.com/ASU-MICS-2028/se-company-a-capstone/issues/6) needed the hi-fi design in the docs package, not only in Figma.

## Who did what

| Person | Part |
|---|---|
| Liza Aikins | The hi-fi design and the screen-reader notes in Figma |
| Joseph Etse | Asked for the export and reviews it |

## AI use

| Part of the change | Tool | What the AI did |
|---|---|---|
| Images | Claude Code (Figma MCP) | Exported the 39 frames as PNGs (read only, nothing in Figma was changed) and shrank them with Pillow |
| Phone and name check | Claude Code (Figma MCP) | Read every text layer in the exported frames to check for real phone numbers and names |
| `hi-fi-designs.md`, plan, this note | Claude Code | Wrote the list of screens from Liza's notes in Figma, ticked the plan box and wrote this note |

## How to check it

Open `docs/ux/hi-fi-designs.md` on GitHub: every row should show its image, and each Figma link should open that frame. The only full phone numbers in the images are the test numbers 024 400 0111 and 024 400 0222; the board shows masked numbers.
