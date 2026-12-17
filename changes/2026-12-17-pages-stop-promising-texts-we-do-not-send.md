---
title: "Patient pages stop promising texts we don't send"
date: 2026-12-17
owner: Joseph Etse
contributors: none
issue: "#30"
pr: "#<PR number, once open>"
ai_used: yes
---

# Patient pages stop promising texts we don't send

## What changed

Two lines on the patient web pages promised texts the product never sends:

- Join page: "We text your ticket and when to leave to this number." is now "We text this number when it’s time to leave."
- Ticket page: "We’ll text you if this changes, and again when it’s time to leave." is now "This page updates itself, and we’ll text you when it’s time to leave." The page reloads the ticket every 10 seconds.

The problem log marks F04 fixed and updates the counts.

## Why

Finding F04 in the [problem log](../docs/ux/evaluation/problem-log.md). The only text a patient gets is "come now" ([decision](../decisions/2026-12-17-no-update-texts-for-now.md)), so the old lines set up a wait for texts that never come.

## Who did what

| Person | Part |
|---|---|
| Joseph Etse | Asked for the fix; reviews the wording |

## AI use

| Part of the change | Tool | What the AI did |
|---|---|---|
| The two lines of page text | Claude Code | Checked which texts the worker sends and rewrote the two lines to match |
| Problem log and this note | Claude Code | Wrote them |

## How to check it

Open `/join`: under the phone number it says "We text this number when it’s time to leave." Join, then open the ticket page: the timing card says "This page updates itself, and we’ll text you when it’s time to leave." `cd frontend && npm test` passes.
