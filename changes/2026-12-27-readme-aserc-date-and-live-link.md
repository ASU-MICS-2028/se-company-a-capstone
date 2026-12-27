---
title: README shows the ASERC date, the new live link and the current H4 result
date: 2026-12-27
owner: Joseph Etse
contributors: none
issue: "#113"
pr: "#<PR number, once open>"
ai_used: yes
---

# README shows the ASERC date, the new live link and the current H4 result

## What changed

- The badge and the status line say we presented at ASERC on 17 Dec 2026 (they said 18 Dec, the submission day).
- The status line and the "Live demo" paragraph point at the live copy on the class Coolify, https://se-a-twen.asumics.online, instead of the stopped VM. The paragraph says the VM was used for the talk and the user tests, and that real-phone USSD and texts are not connected to the new copy yet.
- The repository map says `deploy/` holds the Coolify runbook too.
- The "Limits" line on H4 now matches the RQ3 section and RESULTS.md: supported for the 15 outages the probe caught (73 runs), not for MTN in general. It still said 26 runs, from before round 3.

## Why

The live copy moved on 19 Dec ([decision](../decisions/2026-12-19-the-live-copy-moves-to-the-class-coolify.md)), so the old links were dead. The H4 line had not been updated when RESULTS.md was.

## Who did what

| Person | Part |
|---|---|
| Joseph Etse | Asked for the changes and checked them |

## AI use

| Part of the change | Tool | What the AI did |
|---|---|---|
| README edits and this file | Claude Code | Found the stale lines, checked the new link answered, checked H4 against RESULTS.md, and wrote the edits |

## How to check it

Open https://se-a-twen.asumics.online/api/health: it shows `{"status":"ok","database":"ok"}`. In README.md, search for `sslip`: it appears only in the sentence about the stopped VM.
