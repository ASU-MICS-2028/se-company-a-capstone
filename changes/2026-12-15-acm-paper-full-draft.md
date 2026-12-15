---
title: Full draft of the ACM paper, with a checklist of every claim
date: 2026-12-15
owner: Micheal Boadi
contributors: Joseph Etse (asked for the draft)
issue: "#13"
pr: "#TBD"
ai_used: yes
---

# Full draft of the ACM paper, with a checklist of every claim

## What changed

- `paper/main.tex`: a full 8-page draft in the ACM `acmart` sigconf format, with the sections the brief asks for. Every fact has a `% src:` comment naming the repo file it comes from. Round 3 numbers, which are not in the repo yet, are in blue with a red "confirm round 3" marker. Work still pending is marked `\todo` in red.
- `paper/references.bib`: 33 new entries, all marked verified (or verified from the abstract) in the team's literature report, with DOIs checked on doi.org.
- `paper/figures/`: three figures copied from `experiment/analysis/out/` and `intelligence/figures/`.
- `paper/main.pdf`: the compiled draft.
- `paper/CHECKLIST.md`: every claim and number with its source, and a box to tick once someone has checked it and reworded it.

## Why

Issue #13: the paper is due on 16 Dec, ahead of ASERC on 18 Dec. On 14 Dec the lecturer said the team may draft the paper with AI, provided we check every fact and reword the text ourselves. The draft follows the research question in `decisions/2026-12-01-paper-research-question.md`.

## Who did what

| Person | Part |
|---|---|
| Joseph Etse | Asked for the draft, set the sources and rules, gave the round 3 numbers |
| Micheal Boadi | Paper owner and reviewer: checks and rewords |

## AI use

| Part of the change | Tool | What the AI did |
|---|---|---|
| `paper/main.tex` | Claude Code | Wrote the full draft from the experiment plan, results, caveats, model card, decisions and the literature report, then edited it for plain wording |
| `paper/references.bib` | Claude Code | Added 33 entries and checked their DOIs on doi.org, Crossref and arXiv |
| `paper/CHECKLIST.md` | Claude Code | Listed every claim with its source and flagged the ones that are inferences, from memory or not yet in the repo |
| `paper/figures/`, `paper/main.pdf` | Claude Code | Copied the figures and compiled the PDF with tectonic |

## How to check it

```
cd paper && tectonic main.tex
```

The PDF should have 8 pages and no "?" citations. Then work through `paper/CHECKLIST.md`.
