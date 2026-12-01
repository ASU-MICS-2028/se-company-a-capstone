---
title: Proposed the paper's research question and added the checked references
date: 2026-12-01
owner: Joseph Etse
contributors: Micheal Boadi (literature search)
issue: "#13"
pr: "#<PR number, once open>"
ai_used: yes
---

# Proposed the paper's research question and added the checked references

## What changed

- A proposed decision with the paper's research question: uncertainty-aware "come now" timing against simpler policies (Part 1), and the conditions where the learned model loses its edge (Part 2).
- `paper/references.bib` with six references from Micheal's search, each checked against the publisher or an index. One reference that could not be found, and one that could not be confirmed, are listed in the decision as not used.

## Why

The team poll picked question 1, and Micheal's search showed close earlier work. The sharper question keeps the poll's choice and gives a result worth reporting either way. Micheal makes the final call.

## Who did what

| Person | Part |
|---|---|
| Micheal Boadi | Literature search and the five candidate directions |
| Joseph Etse | Chose to build on directions 1 and 4 |

## AI use

| Part of the change | Tool | What the AI did | What a person checked or changed |
|---|---|---|---|
| Reference check and BibTeX | Claude Code | Looked up each reference; found one with no record and one unconfirmed; wrote the BibTeX | Joseph read the assistant's summary and ran the tests |
| Research question and decision | Claude Code | Drafted the question from the poll, the search and the #72 results | Joseph chose to build on directions 1 and 4 and read the summary |

## How to check it

Read the decision. Open each DOI in `paper/references.bib`. Run `python3 scripts/index.py --check` and `python3 -m unittest discover -s tests`.
