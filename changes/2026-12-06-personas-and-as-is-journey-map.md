---
title: Personas and the as-is journey map
date: 2026-12-06
owner: Liza Aikins
contributors: none
issue: "#6"
pr: "#<PR number, once open>"
ai_used: yes
---

# Personas and the as-is journey map

## What changed

Two new files in `docs/ux/`:

- `personas.md`: three evidence-based personas. **Adwoa Boateng** (primary; trader with a button phone; USSD and SMS), **Kwame Owusu and his mother Maame Akosua** (web join for a parent with low vision: the accessibility need), and **Nurse Comfort Asante** (staff board). Each has a story, goals, frustrations, devices and channels, language, two user stories in the course format, and a "backed by" line. Every claim cites a finding, a survey question, an interview or a reference.
- `journey-map-as-is.md`: Adwoa's OPD visit today in ten stages, each with what she does, what staff do, the pain point, the evidence and the Twɛn opportunity. Five stages are marked "Twɛn won't change this". It includes a Mermaid diagram.

A new decision (proposed): Adwoa reads short English menus such as MoMo `*170#`; Twi is a nice-to-have. The #6 plan has the personas box ticked and a log line.

## Why

#6 needs two or more personas, including one with an accessibility need. The as-is journey map shows where today's visit loses time, which the flows and wireframes build on. Adwoa's language changed so the primary persona fits the English-only decision.

## Who did what

| Person | Part |
|---|---|
| Liza Aikins | Chose the persona shapes (companion and parent for the accessibility need), raised and decided the change to Adwoa's language after asking the team, reviewed the personas and the journey map, and corrected stage 3 of the map |

## AI use

| Part of the change | Tool | What the AI did | What a person checked or changed |
|---|---|---|---|
| Personas | Claude Code | Drafted the three personas from the findings, interviews and proposal; read the 2021 census article [4] and the GSMA report [7] to check the figures quoted (4.9 million without a smartphone; 7% of people with a visual impairment own a smartphone) | Liza read the personas and the decision |
| Adwoa's language decision | Claude Code | Drafted the decision from Liza's point and her choice | Liza read the personas and the decision |
| As-is journey map | Claude Code | Drafted the ten-stage table, the Mermaid diagram and the summary from the findings, interviews and references [1] and [2] | Liza read the journey map and corrected stage 3: Twɛn can't shorten the wait for a car, only plan around it, so it is now marked "won't change" |

## How to check it

- Open `docs/ux/personas.md` and check that every goal and frustration cites a source.
- Open `docs/ux/journey-map-as-is.md` on GitHub and check that the diagram draws.
- Run `python3 scripts/index.py --check` and `python3 -m unittest discover -s tests`. Both pass.
