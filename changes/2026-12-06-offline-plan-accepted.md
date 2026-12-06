---
title: The offline staff board plan is accepted and matches contract v0.2.1
date: 2026-12-06
owner: Kobina Opei Jr.
contributors: Joseph Etse, Eric Sunu
issue: "#10"
pr: "#<PR number, once open>"
ai_used: yes
---

# The offline staff board plan is accepted and matches contract v0.2.1

## What changed

- The [offline staff board decision](../decisions/2026-11-30-offline-staff-board-works-from-a-local-copy-and-replays-on-reconnect.md) is now `accepted`.
- Its wording matches Eric's contract v0.2.1 (#80): texts are held through `Clinic.boardLastSeenAt` and `textsHeldSince`, not `smsStatus`; the board sends `pending` on its events poll; and the 409s are named (`urn:twen:problem:ticket-conflict`, `day-closed`, `code-taken`).
- A laptop becomes the front-desk board through a one-time switch on that device. Only that board issues walk-ins offline and sends `pending`.

## Why

PR #77 merged before these last edits went in. Joseph's approval on #77 asked for the three wording fixes, and for the status to become `accepted` once Eric agreed. Eric agreed on #77.

## Who did what

| Person | Part |
|---|---|
| Kobina Opei Jr. | Chose the one-time device switch, read the changes |
| Joseph Etse | Asked for the wording fixes and the front-desk question |
| Eric Sunu | Agreed the contract additions (#80) |

## AI use

| Part of the change | Tool | What the AI did |
|---|---|---|
| Decision edits and this file | Claude Code | Wrote the wording fixes from Joseph's review and contract #80, added the switch Kobina chose, and marked the decision accepted. Kobina read the changes |

## How to check it

Read the decision. Run `python3 scripts/index.py --check` and `python3 -m unittest discover -s tests`: both pass.
