---
title: "Final README: the project's front page"
date: 2026-12-16
owner: Joseph Etse
contributors: none
issue: "none (the final README for Milestone 3; no issue owns it)"
pr: "#148"
ai_used: yes
---

# Final README: the project's front page

## What changed

`README.md` is rewritten as the project's front page for Milestone 3 and ASERC. It was the start-of-project page (milestones, workstreams that "can start now", a proposal "awaiting approval"). Now it says what Twɛn is, the research question, how the pieces fit (two Mermaid diagrams), how the team split the work (a Mermaid diagram with one subgraph per person, and a team table), how the experiment's referee was set up, the results for RQ1 to RQ3, the online-only comparison and the wait-time model, the MTN probe and user research, ethics, the availability maths, how to reproduce and run everything, and an AI-use declaration.

Every number comes from a file in the repo, linked next to it: `experiment/analysis/RESULTS.md` and `CAVEATS.md`, `experiment/results-v3/README.md`, `intelligence/RESULTS.md`, `docs/intelligence/model-card.md`, `docs/quality/availability-and-reliability.md`, `docs/ux/research/findings.md` and `docs/ethics/README.md`. Each person's work comes from the plans' `owner` fields and the `owner` and `contributors` fields in `changes/`.

Still to fill, each marked in the README with an HTML comment that names its source file:

- the three-round totals (after `analyse.py` is rerun with `results-v3`), H4 on measured MTN outages, and the final probe numbers
- the demo VM's address, now `<demo URL>`
- the animations from the talk deck (`<!-- GIF: ... -->` slots, with draft alt text); the README uses the repo's own figures and wireframes until then

The Mermaid colours are Liza's product palette from `frontend/src/styles/tokens.css`.

## Why

The README is the first thing the lecturer and ASERC visitors see, and the old one described a project that had not started.

## Who did what

| Person | Part |
|---|---|
| Joseph Etse | Asked for the rewrite, set the sources and rules, reviews the text |

## AI use

| Part of the change | Tool | What the AI did |
|---|---|---|
| `README.md` text | Claude Code | Wrote the README from the paper, results files, model card, ethics notes, decisions, plans and change files, with a link to the source of each number |
| Mermaid diagrams | Claude Code | Drew the system, experiment and team-split diagrams and render-checked them with mermaid-cli |
| Checks | Claude Code | Checked every relative link with `ls`, timed `analyse.py` and `availability.py` on a scratch copy, and copied the run commands from the backend, frontend, deploy and intelligence READMEs |
| This file | Claude Code | Wrote this change file |

## How to check it

Open the README on the PR's branch on GitHub: all three Mermaid diagrams should draw, and every image and avatar should load. Then:

```bash
python3 scripts/index.py --check
python3 -m unittest discover -s tests
```
