---
title: The paper reports the user tests and drops two stale lines
date: 2026-12-17
owner: Joseph Etse
contributors: none
issue: "#13"
pr: "#182"
ai_used: yes
---

# The paper reports the user tests and drops two stale lines

## What changed

- Methodology: after the expert inspection, the paper now gives the design review by one person and the user tests of 17 December (3 people, 8 of 9 tasks done without help, SUS 80, 97.5 and 75, mean 84.2). Brooke (1996) added to the references.
- Threats and future work: the 901st-ticket bug is now described as fixed on 17 December, after the runs, with S7 still to be run again.
- Ethics: one sentence on the three participants' consent and what was not recorded.
- AI use: points to the right section with `\ref`, and says Joseph ran the user tests, not the AI.
- CCS concepts added above the keywords.
- The red author-check marker is removed from the AI-use declaration (Joseph Etse confirmed for the team), and ACM COMPASS 2027 is confirmed as the target; plan 13 and the checklist are ticked to match.
- `main.pdf` rebuilt with tectonic: 9 pages, no undefined references.

## Why

The paper said no user test or SUS had been run, and that the 901st ticket still failed. Both stopped being true on 17 December ([results.md](../docs/ux/evaluation/results.md), [decision](../decisions/2026-12-17-the-clouds-901st-ticket-says-full-for-today.md)).

## Who did what

| Person | Part |
|---|---|
| Joseph Etse | Ran the user tests; asked for the paper to be brought up to date |

## AI use

| Part of the change | Tool | What the AI did |
|---|---|---|
| Paper check | Claude Code | Read the paper against RESULTS.md, results.md and the decisions, and listed stale lines |
| New sentences and rebuild | Claude Code | Drafted the new and changed sentences, added the reference and CCS concepts, rebuilt the PDF |

## How to check it

`cd paper && tectonic main.tex`, then open `main.pdf`: section 4 gives the SUS scores, and the threats section says the 901st-ticket bug was fixed after the runs.
