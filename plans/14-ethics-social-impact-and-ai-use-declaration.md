---
issue: 14
title: Ethics, social impact and AI use declaration
workstream: paper
owner: Kobina Opei Jr.
status: done
milestone: M3 Final and ASERC
depends_on: #1
---

# Ethics, social impact and AI use declaration

Issue: [#14](https://github.com/ASU-MICS-2028/se-company-a-capstone/issues/14)

## Goal

Ethical, Social and Impact Considerations (10%), and the AI Use Declaration the brief makes mandatory.

## Done when

- [x] Ethics analysis: privacy, consent, bias, inclusion, harm
- [x] Real-world impact for the African context, with evidence
- [x] AI Use Declaration compiled from `changes/` (filter `ai_used: yes`)

## Inputs and outputs

- **Uses:** `changes/index.md`; the #1 decision
- **Produces:** `docs/ethics.md`; the paper's ethics and AI sections

## Steps

1. Ethics review of the chosen product
2. Impact argument
3. Compile the AI declaration near the end

## Out of scope

- Nothing listed yet

## Log

- 2026-11-14: Plan created with the repository setup.
- 2026-12-16: Draft in `docs/ethics/README.md` and the AI-use log compiled by `scripts/ai_declaration.py` (Claude Code, for Kobina to check). Boxes ticked after Kobina's check.
- 2026-12-16: R10 closed in the risk register; stale facts in the draft updated (#142 merged, accessibility check run). Boxes still wait for Kobina's reword.
- 2026-12-16: Kobina rewrote sections 1, 2 and 4 of `docs/ethics/README.md` in their own words (facts checked by Claude Code) and agreed the D1 to D6 table. All three boxes ticked. Rerun `scripts/ai_declaration.py` after the last merge.
