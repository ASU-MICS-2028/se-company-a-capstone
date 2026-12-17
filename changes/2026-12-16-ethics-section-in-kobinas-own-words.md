---
title: Ethics section rewritten in Kobina's own words; #14 boxes ticked
date: 2026-12-16
owner: Kobina Opei Jr.
contributors: none
issue: "#14"
pr: "#161"
ai_used: yes
---

# Ethics section rewritten in Kobina's own words; #14 boxes ticked

## What changed

- `docs/ethics/README.md`: the ethics analysis (privacy, consent, fairness, inclusion, harm), the impact section and the AI Use Declaration are now Kobina's own words, replacing Claude Code's draft from #142. The Act 843 question table (D1 to D6) is unchanged; Kobina read and agreed with it. The "draft" warning at the top is replaced by a line saying who wrote what.
- Plan 14: all three boxes ticked, status done.

## Why

The course rule says the paper's text must be the students' own words ([knowledge note](../knowledge/the-paper-must-be-written-by-the-students.md)). The #142 draft was source material only.

## Who did what

| Person | Part |
|---|---|
| Kobina Opei Jr. | Wrote every paragraph of sections 1, 2 and 4, one section at a time, and corrected them after the fact check |

## AI use

| Part of the change | Tool | What the AI did |
|---|---|---|
| Facts for each section | Claude Code (Anthropic) | Listed the facts from the repo for each section, checked Kobina's paragraphs against them and pointed out errors (for example, the text says when to leave, not when it is your turn; only the number is deleted) |
| Assembling the file | Claude Code (Anthropic) | Put Kobina's paragraphs into the file with source links, kept the agreed D1 to D6 table, and counted merged PRs without a formal approval (77 of 114 on 17 Dec) for the AI section |
| Figures brought in line with the paper | Claude Code (Anthropic) | On Joseph's request, replaced the offline-board figures from the #142 draft (15,505 taps, 140 outages) with the paper's (32,550 taps, 128 conflicts), and refreshed the change-file and approval counts |

## How to check it

Read `docs/ethics/README.md`. Sections 1, 2 and 4 should match what Kobina wrote in the project thread on 16 Dec. `python3 scripts/index.py --check` and `python3 -m unittest discover -s tests` pass.
