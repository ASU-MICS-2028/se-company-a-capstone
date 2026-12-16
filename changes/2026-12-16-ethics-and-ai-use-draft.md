---
title: Draft ethics, impact and AI-use notes, with the AI-use log compiled from changes/
date: 2026-12-16
owner: Kobina Opei Jr.
contributors: Eric Sunu (review)
issue: "#14"
pr: "#142"
ai_used: yes
---

# Draft ethics, impact and AI-use notes, with the AI-use log compiled from changes/

## What changed

- `docs/ethics/README.md` (draft): the ethics analysis (privacy, consent, fairness, inclusion, harm), the impact argument for Ghanaian OPDs, answers to the regulator question sheet behind risk R10, and the facts the AI Use Declaration rests on. Each point names its evidence and what is still weak.
- `scripts/ai_declaration.py` and `tests/test_ai_declaration.py`: compile every change file's AI-use table into `docs/ethics/ai-use-log.md`, with totals, the tools named, and the changes where no check by a person is recorded. `--check` says whether the log is out of date.
- `docs/ethics/ai-use-log.md`: the log as of 16 Dec.
- Decision: the AI-use log is generated, not written by hand.
- **Purpose notice in the text (SEC12):** the "come now" text, the only text a patient gets, now ends with "We keep your number only for this visit and delete it after 30 days." (`body()` in `backend/app/worker.py`). Two new tests check it is there and fits one SMS for a clinic name up to 30 characters. For Eric's review, as backend owner.
- `docs/ethics/checks-claude-reran-2026-12-16.md`: the checks Claude Code re-ran for the AI-use rows no person has confirmed. No change file's check column was edited.
- Plan 14: status `doing` and a log line. No box ticked: Kobina ticks them after checking the draft.

## Why

[Plan 14](../plans/14-ethics-social-impact-and-ai-use-declaration.md) and rubric row F (10%). The brief makes the AI Use Declaration mandatory. Sprint 5 listed #14 as not started.

Kobina asked on 16 Dec to fix the two gaps the draft found: USSD and desk patients never got the purpose notice that SEC12 (a Must) requires, and 31 AI-use rows say a check is not yet done or confirmed.

## Who did what

| Person | Part |
|---|---|
| Kobina Opei Jr. | Owns #14; asked for the draft on 16 Dec; checks and rewords it |
| Eric Sunu | Reviewed the PR as backend owner, including the new "come now" text |

## AI use

| Part of the change | Tool | What the AI did |
|---|---|---|
| Ethics and impact draft, R10 answers | Claude Code | Wrote the draft from the repository's decisions, research findings, model card, budget, paper and code, and checked each code claim against `main` |
| AI-use log script, tests and log | Claude Code | Wrote the script and its tests, ran them, and generated the log |
| Purpose notice in the text and its tests | Claude Code | Wrote the sentence to fit 160 characters, added the tests, and ran the whole backend suite on PostgreSQL 16 (256 passed) |
| Re-run of unconfirmed checks | Claude Code | Ran `data-model-check.sh` (0 failed) and the backend suite, and wrote down that these are AI re-runs, not checks by a person |
| Decision, plan log line, this file | Claude Code | Wrote them |
| Review fix | Claude Code | In Eric's review, found that row D3 of the regulator sheet still said the notice was not in the text, and corrected it; re-ran the backend suite (256 passed) and the repo checks |

## How to check it

```bash
python3 -m unittest discover -s tests          # includes 4 new tests for the log script
python3 scripts/ai_declaration.py --check      # 0 = the log matches changes/
python3 scripts/index.py --check
cd backend && pytest -q tests/test_worker.py   # needs PostgreSQL (backend/README.md)
```

Then read `docs/ethics/README.md` and check each "Still weak" point against the file it links.
