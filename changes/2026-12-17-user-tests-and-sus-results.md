---
title: User tests with three people and their SUS scores
date: 2026-12-17
owner: Joseph Etse
contributors: none
issue: "#30"
pr: "#181"
ai_used: yes
---

# User tests with three people and their SUS scores

## What changed

`docs/ux/evaluation/results.md` reports the user tests run on 17 Dec: three people (two on the web, one on USSD), three tasks, and SUS scores of 80, 97.5 and 75 (mean 84.2). It lists the problems they found and what we did about each. It also records an informal design review by one more person, whose comments on colours and layout led to most of the design changes in #162, #163, #164 and #166. The evaluation README, the protocol's status line and plan 30 now say the tests were run.

## Why

#30 asks for 3 to 5 user tests with SUS. Until now the folder said no user test had been run.

## Who did what

| Person | Part |
|---|---|
| Joseph Etse | Ran the three sessions, typed in the answers, gave the reason P3 skipped task 3 |

## AI use

| Part of the change | Tool | What the AI did |
|---|---|---|
| The SUS form | Claude Code | Built the one-page form that collected the answers and scored them |
| `results.md` and the README lines | Claude Code | Drafted the report from the saved answers, checked each SUS score by hand, and linked the fixes |

## How to check it

Open `docs/ux/evaluation/results.md`. For each row in "SUS scores", add (odd answers minus 1) and (5 minus even answers), then multiply by 2.5: you get 80, 97.5 and 75.
