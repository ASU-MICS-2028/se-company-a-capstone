---
title: No update texts for now; the "come now" text is the only text
date: 2026-12-17
status: accepted
deciders: Joseph Etse (Scrum Master)
issue: "#5"
ai_used: yes
---

# No update texts for now; the "come now" text is the only text

## Context

The [3 Dec decision](2026-12-03-text-patients-when-their-time-moves-15-minutes.md) planned an update text whenever a waiting patient's expected start moves by 15 minutes or more (FR31, a Should), to be built 11 to 14 Dec after the Musts. It was not built: the experiment, the paper and the live deployment took that time. The worker sends only the "come now" text, which carries the purpose notice ([worker](../backend/app/worker.py)).

## Decision

FR31 stays a Should but is not in this term's product. A patient gets one text, "come now". A patient who wants a newer time can dial `*920*260#` and choose "Check my ticket", or reload the web ticket page, which refreshes every 10 seconds.

## Options we rejected

- **Build it now:** too late to test it properly before the talk, and every update text costs an SMS.

## Consequences

- The requirements matrix still lists FR31; it should be marked not built for this term.
- The user tests showed the gap once: a USSD tester dialled again to see the full time ([results](../docs/ux/evaluation/results.md)).
- A pilot would show how often times really move by 15 minutes, and so what the texts would cost.

## AI use

Claude Code wrote this file from the 3 Dec decision and the worker code. Joseph Etse asked for it while closing out the open decisions.
