---
title: Twɛn runs as an iPhone app
date: 2026-12-16
owner: Joseph
contributors: none
issue: "#113"
pr: "#<PR number, once open>"
ai_used: yes
---

# Twɛn runs as an iPhone app

## What changed

New `mobile/` folder: a Capacitor iOS app that opens the live demo site (https://34.155.161.246.sslip.io). It has been installed and tried on an iPhone 12 over mobile data: the join page and the staff sign-in both load. [mobile/README.md](../mobile/README.md) says how to build and install it.

## Why

For the 17 Dec presentation we want to hand Dr Ebo a phone with Twɛn on it, not only a browser tab. The app is a shell around the web pages, so there is one codebase to keep right. We are not putting it on the App Store, and patients without a smartphone still use USSD and SMS.

## Who did what

| Person | Part |
|---|---|
| Joseph | Asked for it, tested it on his phone |

## AI use

| Part of the change | Tool | What the AI did |
|---|---|---|
| Capacitor project, build and install | Claude Code | Made the project, built and signed it, installed it on the phone, fixed the page sitting under the clock |
| README and this note | Claude Code | Drafted them |
