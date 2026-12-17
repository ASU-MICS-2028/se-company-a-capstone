---
title: IEEE version of the paper
date: 2026-12-17
owner: Joseph Etse
contributors: none
issue: "#13"
pr: "#<PR number, once open>"
ai_used: yes
---

# IEEE version of the paper

## What changed

`paper/ieee.py` builds `paper/main-ieee.tex` from `paper/main.tex`, and `paper/main-ieee.pdf` is the compiled result (11 pages, two columns). The text is the same as the ACM version. Only the wrapper changes: the IEEEtran conference class, one author block for all six of us (Nyansapo Systems, Ashesi University, Berekuso, Ghana), the abstract and index terms in IEEE style, an "Acknowledgment" heading and IEEEtran references. The ACM-only lines (`\shortauthors`, `\ccsdesc`) are dropped.

## Why

In Lecture 20 the lecturer said the paper format "is IEEE", while `main.tex` uses the ACM template for COMPASS. This way we can hand in either one. The text lives in one place, so a fix to `main.tex` reaches both versions once `ieee.py` is rerun.

## Who did what

| Person | Part |
|---|---|
| Joseph Etse | Asked for the IEEE version and reviews it |

## AI use

| Part of the change | Tool | What the AI did |
|---|---|---|
| `paper/ieee.py` | Claude Code | Wrote the script that swaps the ACM preamble, author block and bibliography style for IEEE ones |
| `paper/main-ieee.tex`, `paper/main-ieee.pdf` | Claude Code | Ran the script, compiled with tectonic and checked the rendered pages |

## How to check it

From `paper/`: `python3 ieee.py && tectonic -X compile main-ieee.tex`. The script stops if a part of `main.tex` it expects to replace is missing or appears twice.
