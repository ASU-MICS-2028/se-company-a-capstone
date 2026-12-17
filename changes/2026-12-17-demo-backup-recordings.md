---
title: "Demo backup recordings"
date: 2026-12-17
owner: Joseph Etse
contributors: none
issue: "#16"
pr: "#<PR number, once open>"
ai_used: yes
---

# Demo backup recordings

## What changed

Plan 16's second box ("Demo script, plus a recorded backup") is ticked, with a log line. The backup is five recordings of the live demo on the VM, made on 17 Dec. They cover every step of the [demo script](../docs/presentation/aserc-demo-script.md):

- USSD joins on an Android and an iPhone, with the "come now" text arriving
- the board running the queue
- the patient's ticket page
- the network cut and the clash shown after reconnecting

The files are in the team's Drive folder for the final, listed in its "Start here" guide. They are not committed: they are large, and some show real phone numbers.

## Why

[Plan 16](../plans/16-aserc-talk-and-live-demo.md) asks for a recorded backup, so the talk can go on if the network or the VM fails during the demo.

## Who did what

| Person | Part |
|---|---|
| Joseph Etse | Recorded all five videos on the live site |

## AI use

| Part of the change | Tool | What the AI did |
|---|---|---|
| Checking the recordings | Claude Code | Looked through frames of each video and matched them to the demo script's steps |
| How to record the network cut | Claude Code | Wrote the step-by-step for the DevTools offline recording |
| This note and the plan line | Claude Code | Wrote them |

## How to check it

Open `plans/16-aserc-talk-and-live-demo.md`: the second box is ticked and the last log line is dated 17 Dec. The recordings are in the team's Drive folder "Twɛn final (17 Dec 2026)", listed under "3 Demo" in "Start here.md".
