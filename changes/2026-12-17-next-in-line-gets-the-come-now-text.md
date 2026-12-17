---
title: Next in line always gets the come-now text
date: 2026-12-17
owner: Joseph Etse
contributors: none
issue: "#52"
pr: "#178"
ai_used: yes
---

# Next in line always gets the come-now text

## What changed

The worker now texts a waiting patient who is next in line (their place is no further back than the staff on duty), even when the wait model's range starts later than their travel time. Before, a patient who chose "Under 15 min" was never texted: the learned model's range never started below about 23 minutes. New test in `backend/tests/test_worker.py`; new proposed decision.

## Why

In the user tests on 17 Dec, four "under 15" tickets got no text while every other band was texted at once. The VM's outbox had no row for them, so nothing had failed to deliver: the worker never queued the text.

## Who did what

| Person | Part |
|---|---|
| Joseph Etse | Ran the user tests that showed it, and reported the missing texts |

## AI use

| Part of the change | Tool | What the AI did |
|---|---|---|
| Diagnosis | Claude Code | Read the VM's tickets and SMS outbox and asked the live predictor for its range at the front of the line |
| The rule, its test, the decision and this note | Claude Code | Wrote them; checked the new test fails without the fix and the full backend suite passes (288) |

## How to check it

`cd backend && pytest -q tests/test_worker.py`: 9 pass. On the VM, join with "Under 15 min" when nobody is ahead: the text goes out within a few seconds.
