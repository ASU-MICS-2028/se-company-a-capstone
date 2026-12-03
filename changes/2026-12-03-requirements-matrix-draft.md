---
title: Drafted the requirements matrix, user stories and traceability for Liza to review
date: 2026-12-03
owner: Joseph Etse
contributors: Liza Aikins (owner of #5; reviews, corrects and takes it over)
issue: "#5"
pr: "#PRNUM"
ai_used: yes
---

# Drafted the requirements matrix, user stories and traceability for Liza to review

## What changed

A new folder, `docs/requirements/`, with three files:

- `requirements-matrix.md`: 84 requirements in the six Prosit 1 classes (29 FR, 19 NFR, 10 ACC, 7 USE, 12 SEC, 7 UST) and 12 constraints. Each row has the user need, "The system shall…", a MoSCoW priority, its source and its screen, channel or WCAG 2.2 criterion. Every NFR has a number.
- `user-stories.md`: 14 user stories with Given / When / Then criteria, each linked to requirement IDs.
- `traceability.md`: every requirement traced to its source, screen or channel, API operation, existing test (or "TBD, #11") and diagram ("TBD, Eric's diagrams issue"), plus the open questions for Liza.

The plan for #5 has its boxes ticked and a log line.

## Why

#5 is overdue, and the docs package, the test plan (#11) and the diagrams (#7) need requirement IDs to cite. Joseph, as Scrum Master, drafted it so the others aren't blocked. It is a draft: Liza owns #5 and reviews, corrects and takes it over.

## Who did what

| Person | Part |
|---|---|
| Joseph Etse | Asked for the draft, set the sources and the format |
| Liza Aikins | Owner of #5: reviews, corrects and owns the result |

## AI use

| Part of the change | Tool | What the AI did | What a person checked or changed |
|---|---|---|---|
| Requirements matrix | Claude Code | Derived all 84 requirements and 12 constraints from findings.md, the scope cut and the other decisions, contract v0.2, PR #80, the proposal draft and PR #79; matched the scope cut's priorities; proposed the NFR numbers not set by a source (marked *proposed*) | Waiting for Joseph: what did you check? |
| User stories | Claude Code | Wrote 14 stories with Given / When / Then criteria and linked each to requirement IDs | Waiting for Joseph: what did you check? |
| Traceability and open questions | Claude Code | Mapped every requirement to its source, channel, API operation and an existing test by name (checked that each cited test name exists); listed where the sources disagree and which requirements have weak evidence | Waiting for Joseph: what did you check? |

## How to check it

- Open `docs/requirements/requirements-matrix.md` and compare the Must, Should and Could rows with `decisions/2026-11-23-cut-scope-to-fit-milestone-2.md`.
- Check that every ID in the matrix has a row in `traceability.md`.
- Run `python3 scripts/index.py --check` and `python3 -m unittest discover -s tests`. Both pass.
