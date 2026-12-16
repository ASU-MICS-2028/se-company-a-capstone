---
title: Screen readers say "number ending 11" for a masked phone number
date: 2026-12-16
owner: Joseph
contributors: Liza (found the problem)
issue: "#6"
pr: "#<PR number, once open>"
ai_used: yes
---

# Screen readers say "number ending 11" for a masked phone number

## What changed

A masked number such as "+233 24\*\*\*\*\*11" used to be read out as "star star star star star". Screen readers now hear "number ending 11". The screen still shows the masked number as before. This covers the ticket page (twice) and the phone column on the staff board.

The `visually-hidden` style moved from the staff stylesheet to `base.css`, so the patient pages can use it too.

## Why

Liza found it while writing the screen-reader notes for #6 (PR #147, `docs/ux/accessibility.md`).

## Who did what

| Person | Part |
|---|---|
| Liza | Found the problem and suggested the wording |
| Joseph | Made the change |

## AI use

| Part of the change | Tool | What the AI did |
|---|---|---|
| `MaskedPhone` component, its test, the two page edits | Claude Code | Wrote the code and the test, ran tsc, eslint and vitest |
| This note | Claude Code | Drafted it |
