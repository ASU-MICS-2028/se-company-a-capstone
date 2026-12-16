---
title: A clearer start page, and the staff device line in the paper
date: 2026-12-17
owner: Joseph Etse
contributors: none
issue: "none"
pr: "#<PR number, once open>"
ai_used: yes
---

# A clearer start page, and the staff device line in the paper

## What changed

The start page (the first screen in the browser and in both phone apps) now has a maroon band with the Twɛn name and the line "Wait at home, not on the clinic bench." Below it are two large cards: "I am a patient, Join today's queue" and "I work at the clinic, Open the staff board". A note at the bottom says the front desk can give a ticket to anyone without a smartphone.

The paper's design section now says all five staff respondents had a desktop computer, three a laptop and two a tablet. It said "all three staff" before the two later survey responses came in.

## Why

The old start page was two plain links on a blank screen, and it is the first thing people see when they open the phone app. The paper line was out of date after the survey update in #157.

## Who did what

| Person | Part |
|---|---|
| Joseph Etse | asked for the redesign, checked it on screen |

## AI use

| Part of the change | Tool | What the AI did |
|---|---|---|
| start page layout and styles | Claude Code | wrote the new `Start()` markup and `App.css` |
| paper line | Claude Code | updated the staff device counts from `findings.md` |
| this note | Claude Code | drafted it |

## How to check it

Run `npm run dev` in `frontend/`, open `/` at phone width and see the maroon band and two cards. Run `npx vitest run` and see all tests pass. Search `paper/main.tex` for "All five staff".
