---
title: The findings count nine survey responses, and the paper says we wrote to the Technion team
date: 2026-12-17
owner: Joseph
contributors: Henry (sent the email)
issue: "#29"
pr: "#157"
ai_used: yes
---

# The findings count nine survey responses, and the paper says we wrote to the Technion team

## What changed

- Two staff responses (a doctor or physician assistant on 29 Nov, a nurse on 2 Dec) were in the survey export but not in the findings. The findings now count 9 responses (3 patients, 5 staff, 1 administrator), and every staff table row, F9, F11, F12 and F14 is updated. The first three staff rows in the export match the old table exactly.
- The paper says nine responses and "three of five staff said cuts are weekly, one monthly and one rarely".
- The model card no longer says the model is not wired into the backend: since #155 it is the default.
- The paper now says we wrote to the Technion SEE team about the Anonymous Bank data and are waiting for a reply. The to-do marker and its checklist box are gone.

## Why

Joseph found the newer export on 17 Dec. Henry sent the email for #136 and has had no reply yet.

## Who did what

| Person | Part |
|---|---|
| Henry | Sent the email to the Technion SEE team |
| Joseph | Exported the survey and asked for the update |

## AI use

| Part of the change | Tool | What the AI did |
|---|---|---|
| Findings tables and paper lines | Claude Code | Tallied the 5 staff rows, checked the first 3 against the old table, rewrote the counts |
| This note | Claude Code | Drafted it |
