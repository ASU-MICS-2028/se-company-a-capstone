---
title: Every screen fits narrow Android phones, and the sign-in page is shorter on phones
date: 2026-12-17
owner: Joseph Etse
contributors: none
issue: "#6"
pr: "#166"
ai_used: yes
---

# Every screen fits narrow Android phones, and the sign-in page is shorter on phones

## What changed

- **Sign-in page:** the form no longer runs past the edge of the screen on narrow phones. This happens on Android phones with a larger "Display size" or text size, and it was what pushed the Sign in button off the page. Fields now shrink to fit their column.
- **Sign-in on phones:** the maroon band at the top is shorter, so the form and its button sit higher.
- **Join page:** the line under the phone field wraps again. A board-only "keep on one line" rule from #162 was also applying to it.

All five screens (start, join, ticket, sign-in, staff board) were checked for anything past the screen edge at 280, 320, 360, 375, 390, 412, 768, 1280 and 1440 px. All are clean.

## Why

Joseph saw the Sign in button overflow on an Android phone.

## Who did what

| Person | Part |
|---|---|
| Joseph Etse | Reported the overflow on his Android phone |

## AI use

| Part of the change | Tool | What the AI did |
|---|---|---|
| `staff.css` fixes | Claude Code (Opus 5.5) | Found the causes with an automatic overflow check at nine screen widths, and wrote the fixes |

## How to check it

`cd frontend && npm run dev`, then open `/staff/sign-in` and `/join` in device mode at 280 px and 360 px. The page does not scroll sideways, and the Sign in button sits inside the card.
