---
title: Experiment plan for the paper's offline staff board study
date: 2026-12-05
owner: Joseph Etse
contributors: none yet
issue: "#13"
pr: "#PRNUM"
ai_used: yes
---

# Experiment plan for the paper's offline staff board study

## What changed

- `docs/quality/offline-board-experiment.md`: the plan for the paper's main experiment. It covers three research questions, five hypotheses with pass criteria, the set-up (Playwright, Toxiproxy, fresh database per run), a 400-run core grid, nine special scenarios, four ablations, the measures and the oracle, real MTN and Telecel network traces, owners, a timeline and threats to validity.

## Why

Micheal raised that the paper rested on simulated data. The two public hospital datasets we checked don't record waits (Guangzhou outpatient: consultation start and payment times only; Rambam: unit entry and exit times only). The offline board can be measured for real, so it becomes the main study. The research question itself changes in #79.

## Who did what

| Person | Part |
|---|---|
| Joseph Etse | Chose the offline-board study as the main experiment |

## AI use

| Part of the change | Tool | What the AI did | What a person checked or changed |
|---|---|---|---|
| Experiment plan | Claude Code | Checked the Guangzhou and Rambam datasets for wait times, then drafted the plan from the offline board decision (#77), contract v0.2.1 (#80) and the board code (#78) | Joseph read the assistant's summary and ran the tests |

## How to check it

Read the plan against the offline board decision in #77 and contract v0.2.1 in #80. Run `python3 scripts/index.py --check` and `python3 -m unittest discover -s tests`.
