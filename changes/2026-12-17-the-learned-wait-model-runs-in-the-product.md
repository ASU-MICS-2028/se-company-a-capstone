---
title: The learned wait model runs in the product
date: 2026-12-17
owner: Joseph
contributors: Henry (the model)
issue: "#9"
pr: "#<PR number, once open>"
ai_used: yes
---

# The learned wait model runs in the product

## What changed

Every ticket's wait range now comes from Henry's gradient-boosting model, with `method: gbm`, on the board, the patient page and USSD. Before, the backend served the naive rule, and `gbm` was a stub. The naive rule still answers if the model ever fails. A queue list asks the model once for all its tickets, so a 150-patient board stays under a second. Decision: [serve the learned wait model by default](../decisions/2026-12-17-serve-the-learned-wait-model-by-default.md).

## Why

We evaluated the model in #9 and report it in the paper, so the product should run it.

## Who did what

| Person | Part |
|---|---|
| Henry | Trained and evaluated the model |
| Joseph | Asked for it in the product |

## AI use

| Part of the change | Tool | What the AI did |
|---|---|---|
| `Learned` adapter, `predict_many`, Dockerfile and compose changes | Claude Code | Wrote them, checked the adapter against Henry's `LearnedPredictor` on 2,000 snapshots |
| Tests | Claude Code | Added four, pinned the USSD screen tests to naive, ran the 284 backend tests and ruff |
| Decision, this note, README and interface doc lines | Claude Code | Drafted them |
