---
title: Competitor review of queue and booking systems
date: 2026-12-06
owner: Liza Aikins
contributors: none
issue: "#29"
pr: "#<PR number, once open>"
ai_used: yes
---

# Competitor review of queue and booking systems

## What changed

`docs/ux/research/competitor-review.md`: one table of seven systems (GHS online slot booking, BawaHealth, Wavetec at Nyaho Medical Centre, Waitwhile, Qminder, QLess, and NHIS `*929#`), with how a patient joins, whether a smartphone or constant internet is needed, whether it predicts the wait or says when to come, who it is for, and what Twɛn does differently. Then the lessons for Twɛn, linked to requirement IDs and findings, and the limits. The #29 plan has the competitor box ticked and a log line.

## Why

#29 needs a competitor review, and the course wants requirements backed by similar systems as well as the literature and stakeholders.

## Who did what

| Person | Part |
|---|---|
| Liza Aikins | Asked for the review and chose to start it while the hi-fi inspiration is pending; reviews the result |

## AI use

| Part of the change | Tool | What the AI did |
|---|---|---|
| Competitor review | Claude Code | Picked the three hosted products and the NHIS USSD service, read every source (vendor pages, the GNA article, the NHIS page, the Graphic article) on 6 Dec, filled each cell only from those sources ("Not stated" otherwise), and drafted the lessons and limits |

## How to check it

- Open each link in the table and check the quoted words.
- Run `python3 scripts/index.py --check` and `python3 -m unittest discover -s tests`. Both pass.
