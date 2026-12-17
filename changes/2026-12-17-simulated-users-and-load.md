---
title: A simulated run of 100 scripted personas through Twɛn, with a load test
date: 2026-12-17
owner: Joseph Etse
contributors: none
issue: "#30"
pr: "#174"
ai_used: yes
---

# A simulated run of 100 scripted personas through Twɛn, with a load test

## What changed

New folder `experiment/simulated-users/`: 100 simulated users (scripted personas, not real participants) do a full visit each, all at once, on a local copy of Twɛn: 40 button-phone patients on USSD, 43 smartphone patients on the web (low-vision 200% zoom, 280 to 412 px phones, a weak network, keyboard only, typos and a missed consent box among them), 13 patients with no phone who get a paper code, and 4 staff on the board (records at the front desk, two nurses, one of whom loses the network, and an administrator). A second script ramps joins, ticket reads and USSD dials from 10 to 300 at once, and checks the default rate limits. The results, raw CSVs and the issues found are in the folder's README.

## Why

Issue #30 asks for user tests with SUS, and we have not run them with real people. This run measures what scripts can measure: whether each task can be finished, in how many steps and how long, what errors appear, layout problems at each phone width, and how the API holds under load. It gives no SUS score and cannot say what real patients or nurses find confusing.

## Who did what

| Person | Part |
|---|---|
| Joseph Etse | Asked for the simulated run, with 100 users and separate personas, and a load test |

## AI use

| Part of the change | Tool | What the AI did |
|---|---|---|
| Personas, scripts and the local stack script | Claude Code | Wrote the persona generator from the personas and findings, the Playwright and USSD journeys, the ramp test and the summary script |
| The runs and the README | Claude Code | Ran them on a Mac, wrote up the measured results and the issues found, and labelled everything as simulated |

## How to check it

See "Reproduce" in `experiment/simulated-users/README.md`. In short: `experiment/simulated-users/stack.sh start ...`, `node experiment/simulated-users/run.mjs`, `node experiment/simulated-users/ramp.mjs ramp`, then `python3 experiment/simulated-users/summarise.py`.
