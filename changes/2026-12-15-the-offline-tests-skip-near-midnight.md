---
title: The offline tests skip near midnight instead of failing
date: 2026-12-15
owner: Joseph Etse
contributors: none
issue: "#15"
pr: "#132"
ai_used: yes
---

# The offline tests skip near midnight instead of failing

## What changed

`backend/tests/test_offline.py`: `ago()` skips the test when a tap meant for today would land on another service day. Taps a whole day back, which are meant for yesterday, are unchanged.

## Why

The tests backdate taps by up to 30 minutes. Run between 00:00 and about 00:30 UTC (Accra is UTC+0), those taps fall on yesterday's closed day and the server rightly answers 409. CI failed this way on 10 Dec (#111) and 15 Dec (#129).

## Who did what

| Person | Part |
|---|---|
| Joseph Etse | Asked for the fix; reviews the PR |

## AI use

| Part | Tool | What the AI did |
|---|---|---|
| The `ago()` change and this file | Claude Code | Found the cause from the failing runs and wrote the change |
