---
title: Design diagrams for Milestone 2, and C4 level 3 with the deployment assumptions
date: 2026-12-06
owner: Eric Sunu
contributors: none
issue: "#85"
pr: "#106"
ai_used: yes
---

# Design diagrams for Milestone 2, and C4 level 3 with the deployment assumptions

## What changed

- **New folder `docs/architecture/diagrams/`**, with 12 Mermaid figures and a [list of them](../docs/architecture/diagrams/README.md):
  - use cases for patients and for staff (UC-1, UC-2);
  - four sequences: join by USSD, the "come now" text through the outbox, two nurses calling next, the offline replay (SD-1 to SD-4);
  - a patient's visit as an activity diagram (AD-1);
  - the ticket's states and the text's states (ST-1, ST-2);
  - data flow, with where phone numbers live and for how long (DF-1);
  - deployment, for development and for the planned demo host (DP-1, DP-2).
- **`docs/architecture/c4.md`** gains level 3 (the API's and the worker's components, C4-3) and the deployment assumptions, with what happens when each part is down. Its stale lines are fixed: offline is a Must, and level 3 is no longer "not drawn yet".
- **Every figure has a Covers line** of requirement IDs, and the list has a table from each requirement to its figures, for the traceability matrix's Diagram column.
- **Built and designed are told apart** in every figure: USSD (#53), the outbox worker and SMS (#52) and the demo host are drawn dashed or dotted, as not built yet.
- Plans: `plans/85-diagrams.md` added; `plans/48-c4-diagrams.md` has every box ticked.

## Why

The lecturer asked for several kinds of diagram besides the architecture, and the rubric marks Architecture and design (5%) and System design (8%) on them ([#85](https://github.com/ASU-MICS-2028/se-company-a-capstone/issues/85)). Level 3 and the deployment view were the open parts of [#48](https://github.com/ASU-MICS-2028/se-company-a-capstone/issues/48).

## Who did what

| Person | Part |
|---|---|
| Eric Sunu | Owner of #85 and #48, who asked for this work |

## AI use

| Part of the change | Tool | What the AI did |
|---|---|---|
| 13 new figures (the 12 in `diagrams/` and C4-3), their keys, the figure list, the deployment assumptions in `c4.md`, both plans, this file | Claude Code | Read the backend and offline-board code, the contract, the data model and the decisions, then drew each figure from them and wrote the text. In C4-1 and C4-2 (drafted on 27 Nov) it only added the Covers lines and the not-built notes, and fixed stale lines. Tagged each figure with requirement IDs and built the requirement table with a script. Rendered every Mermaid block with the Mermaid CLI and checked every relative link and anchor |
| SD-1 corrected to match the USSD code | Claude Code | A second Claude Code pass read SD-1 against PR #105's code and moved the active-ticket check after the first menu choice, added the session retry key (the phone rule alone does not stop a late retry), and marked USSD as built in PR #105. Re-rendered with the Mermaid CLI: no errors |

## How to check it

1. Open each file in `docs/architecture/diagrams/` and `docs/architecture/c4.md` on GitHub: every diagram should draw.
2. Locally, from the repo root, render one file (the command is in the [list's last section](../docs/architecture/diagrams/README.md#checking-the-diagrams)); it stops with an error if a block doesn't parse.
3. `python3 scripts/index.py --check` and `python3 -m unittest discover -s tests` pass.
