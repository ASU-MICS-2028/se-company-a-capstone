---
title: Twɛn runs as an Android app too
date: 2026-12-17
owner: Joseph
contributors: none
issue: "#113"
pr: "#<PR number, once open>"
ai_used: yes
---

# Twɛn runs as an Android app too

## What changed

`mobile/android/`: the same Capacitor shell as the iPhone app, for Android. It opens the live demo site. It was built and installed on a Nothing phone on 17 Dec. [mobile/README.md](../mobile/README.md) has the build and install steps.

## Why

Joseph wants a second phone for the demo, so both the patient and staff sides can be shown on a real device.

## Who did what

| Person | Part |
|---|---|
| Joseph | Asked for it, connected the phone |

## AI use

| Part of the change | Tool | What the AI did |
|---|---|---|
| Android project, build and install | Claude Code | Added the Android platform, built the debug app, installed it over USB |
| README section and this note | Claude Code | Drafted them |
