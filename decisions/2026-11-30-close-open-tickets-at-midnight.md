---
title: Close every open ticket at midnight
date: 2026-11-30
status: accepted
deciders: Joseph Etse (Scrum Master), for the team
issue: "#50"
ai_used: yes
---

# Close every open ticket at midnight

## Context

The review of PR #70 found that tickets still open at the end of a day stay in the next day's queue. The board then shows two `B-001`s, call-next calls yesterday's patient first, and the one-ticket-per-phone rule refuses that patient today ("already holds ticket B-001") until staff cancel by hand. Contract v0.2 does not say what happens at the end of a day, but it already ends the patient's web ticket page at midnight.

## Decision

At midnight (clinic local time, Africa/Accra), the backend moves every ticket still `waiting`, `notified`, `arrived` or `called` to `cancelled`, and logs a `system` event with the reason `end_of_day`. A ticket is only ever part of the day it was issued.

## Options we rejected

- **Only count today's tickets in the queue, call-next and the phone rule, and leave old tickets open.** It also fixes the bug, but it leaves tickets open forever, so the log never says how each one ended, and every query has to remember the day filter.
- **Staff close them by hand.** Someone will forget, and the next morning starts broken.

## Consequences

- Eric adds the midnight close to #50 (#70), with a test that moves a ticket back a day and checks it is closed and the same phone can join again.
- The paper's figures count end-of-day closures separately from real cancellations, using the `end_of_day` reason.
- A contract note (0.2.x, non-breaking) can say that tickets end with their day.

## AI use

Claude Code wrote this file from Joseph's decision and the #70 review.
