---
title: Final pass on the ACM paper with the final experiment results
date: 2026-12-17
owner: Joseph Etse
contributors: none
issue: "#13"
pr: "#<PR number, once open>"
ai_used: yes
---

# Final pass on the ACM paper with the final experiment results

## What changed

- `paper/main.tex`: every result from before the final analysis is replaced with the numbers in `experiment/analysis/RESULTS.md`, `CAVEATS.md`, `out/` and `experiment/results-measured/README.md` (PR #152). The abstract, Table 1 and the conclusion now use all rounds: 32,550 taps with none lost or duplicated (bound 9.20e-05), 128 of 128 conflicts shown, 0 of 307 runs failed (bound 0.010), 0 of 18,346 silent differences.
- H4 is written up: 26 of 26 measured size-100 runs that lost the link caught up within 60 s (lower bound 0.87), measured-300 9 of 10, and the 31-minute outage replay emptied 15.7 s after the link came back.
- The probe section uses the full 14 to 16 Dec file and both files' working-day figures. The text holds paragraph uses the 62 holds of all rounds.
- H3 now uses the analysis wording ("not supported as stated").
- The predictor section says the backend serves the learned model by default (PR #155).
- New lines on the AI expert usability review (PR #151), stating that no user tests or SUS were run.
- Gaps 1 to 3: the paper reports a quick ACM DL web search, says it was not systematic, and cites ODK Tables (new entry in `references.bib`, DOI checked on Crossref).
- Target venue: ACM COMPASS 2027, for Joseph to confirm.
- Two sentences that a `% src:` comment had hidden from the PDF are printed again. Two deviation lines corrected from CAVEATS.md (ablations in round 3; the round-3 tag is on `main`).
- `paper/CHECKLIST.md` updated; `paper/main.pdf` rebuilt with tectonic.
- Survey and Technion lines left alone: PR #157 changes them.

## Why

Issue #13: the paper is due on 17 Dec and still had `\todo` markers and results from before the final analysis.

## Who did what

| Person | Part |
|---|---|
| Joseph Etse | Asked for the pass, owns the paper, confirms the venue |

## AI use

| Part of the change | Tool | What the AI did |
|---|---|---|
| `paper/main.tex` results, H4, probe, holds, predictor, UX and venue lines | Claude Code | Rewrote the lines from the repo's result files and kept the `% src:` comments |
| Gaps 1 to 3 check and COMPASS scope | Claude Code | Ran quick web searches and checked the ODK Tables DOI on Crossref |
| `paper/CHECKLIST.md`, `paper/main.pdf`, this note | Claude Code | Updated the checklist, rebuilt the PDF, wrote this note |

## How to check it

```sh
cd paper && tectonic main.tex
grep -n 'todo{' main.tex   # two left: the Technion notice (PR #157) and the authors' AI-use confirmation
```

Compare each changed number with its `% src:` file.
