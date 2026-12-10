---
title: Knowledge notes from Lectures 16 to 20
date: 2026-12-10
owner: Joseph Etse
contributors: none
issue: "#17"
pr: "#121"
ai_used: yes
---

# Knowledge notes from Lectures 16 to 20

## What changed

Twelve notes in `knowledge/`, one idea each, from Lectures 16 to 20:

- **Lecture 16 (architecture styles):** object storage for media; one system can combine styles.
- **Lectures 17 and 18 (availability and reliability):** quality attribute scenarios; availability from uptime, MTBF and MTTR; strict versus lenient availability; reading MTBF and MTTR from a failure timeline; series and parallel availability.
- **Lecture 19:** the final exam is an architecture design plus a calculation.
- **Lecture 20:** the final assessment day (talk and interviews); the system as proof of concept for a research question; where research questions come from; the paper must be written by the students.

## Why

The knowledge base covered Lectures 1 to 15. Lecture 20 changes how we present: the ASERC talk and paper must lead with the research question, every member speaks, and the paper text must be our own.

## AI use

| Part | Tool | What the AI did |
|---|---|---|
| All twelve notes | Claude Code | Drafted each note from the lecture summaries and tied it to Twɛn |

## How to check it

`python3 scripts/index.py --check` and `python3 -m unittest discover -s tests`.
