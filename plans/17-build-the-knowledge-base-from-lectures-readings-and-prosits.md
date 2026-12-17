---
issue: 17
title: Build the knowledge base from lectures, readings and Prosits
workstream: knowledge
owner: Joseph Etse
status: in-progress
milestone: M1 Proposal
depends_on: none
---

# Build the knowledge base from lectures, readings and Prosits

Issue: [#17](https://github.com/ASU-MICS-2028/se-company-a-capstone/issues/17)

## Goal

Turn everything the course has taught us into small linked notes, so nobody has to reread transcripts or PDFs.

## Done when

- [ ] Atomic notes in `knowledge/` from every lecture (1-14 so far; add each new lecture as its notes arrive), the course documents and readings
- [ ] Learnings from Prosit 1, Prosit 2 and the AOS notification design in `learnings/`
- [x] Indexes generated
- [ ] Each teammate reviews the notes for their own workstream and fixes errors

## Inputs and outputs

- **Uses:** Lecture transcripts, course PDFs, our Prosit deliverables
- **Produces:** `knowledge/`, `learnings/`

## Steps

1. First pass generated with AI help (see `changes/`)
2. Each teammate checks the notes for their workstream

## Out of scope

- Nothing listed yet

## Log

- 2026-11-14: Plan created with the repository setup.
- 2026-11-14: First pass done: 258 knowledge notes (lectures 1-13, course documents, readings, our Prosit work) and 10 learnings, generated with AI help and deduplicated. Next: each owner reviews the notes for their workstream.
- 2026-12-17: Ticked indexes: `scripts/index.py` builds every `index.md`, and the `indexes` workflow rebuilds them on each push to `main`.
