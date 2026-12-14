---
title: The USSD helper needs a real team phone
date: 2026-12-10
owner: Joseph Etse
contributors: Elikplim Sunu
issue: "#16"
pr: "#119"
ai_used: yes
---

# The USSD helper needs a real team phone

## What changed

- `scripts/ussd.sh` no longer falls back to the made-up number. It stops with a message unless `PHONE` is set.
- `docs/scrum/milestone-2-demo-script.md`: setup points 6 and 7 say to `export PHONE=<team phone>` before the demo, and why.

## Why

A dry run of the demo showed the worker queues a "come now" text for the USSD patient too. With the Nalo key loaded, it would have gone to the made-up number, which may belong to a stranger.

## AI use

| Part | Tool | What the AI did |
|---|---|---|
| Script and doc edits | Claude Code | Wrote the edits and this file |
