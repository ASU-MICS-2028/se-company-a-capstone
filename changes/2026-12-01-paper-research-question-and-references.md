---
title: Proposed the paper's research question and added the checked references; rewrote it around the offline board study on 5 Dec
date: 2026-12-01
owner: Joseph Etse
contributors: Micheal Boadi (literature search)
issue: "#13"
pr: "#79"
ai_used: yes
---

# Proposed the paper's research question and added the checked references

## What changed

- A proposed decision with the paper's research question: uncertainty-aware "come now" timing against simpler policies (Part 1), and the conditions where the learned model loses its edge (Part 2).
- `paper/references.bib` with six references from Micheal's search, each checked against the publisher or an index. One reference that could not be found, and one that could not be confirmed, are listed in the decision as not used.

- **5 Dec:** the question is rewritten around the offline staff board study (experiment plan in #92), with the wait-time comparison kept as a smaller, labelled section. Two references added and checked: Kleppmann et al. 2019 (local-first software) and Feng et al. 2023 (the Guangzhou consultation-time dataset).

## Why

The team poll picked question 1, and Micheal's search showed close earlier work. The sharper question keeps the poll's choice and gives a result worth reporting either way. Micheal makes the final call.

On 5 Dec Micheal raised that the results would rest on simulated data. Neither public hospital dataset we checked (Guangzhou, Rambam) records waits, and the offline board can be measured for real, so it becomes the main study.

## Who did what

| Person | Part |
|---|---|
| Micheal Boadi | Literature search and the five candidate directions |
| Joseph Etse | Chose to build on directions 1 and 4; on 5 Dec chose the offline board study |
| Micheal Boadi | Raised the concern about simulated data |

## AI use

| Part of the change | Tool | What the AI did | What a person checked or changed |
|---|---|---|---|
| Reference check and BibTeX | Claude Code | Looked up each reference; found one with no record and one unconfirmed; wrote the BibTeX | Joseph read the assistant's summary and ran the tests |
| Research question and decision | Claude Code | Drafted the question from the poll, the search and the #72 results | Joseph chose to build on directions 1 and 4 and read the summary |
| Research question rewrite and two new references (5 Dec) | Claude Code | Checked the Guangzhou and Rambam datasets for wait times, rewrote the decision around the offline board study, checked the two new references against Crossref | Joseph chose the offline-board study after the two public datasets turned out to have no waits, and read the summary |
| Oracle checks moved to Joseph (5 Dec, Sprint 4 planning) | Claude Code | Updated the Consequences line to match the Sprint 4 backlog | Joseph read the full Sprint 4 backlog and agreed the items, owners and the moves off Eric |

## How to check it

Read the decision. Open each DOI in `paper/references.bib`. Run `python3 scripts/index.py --check` and `python3 -m unittest discover -s tests`.
