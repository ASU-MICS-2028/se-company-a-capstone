---
title: Final survey instruments, and the decision to close the survey at 7 responses
date: 2026-12-10
owner: Liza Aikins
contributors: none
issue: "#29"
pr: "#TBD"
ai_used: yes
---

# Final survey instruments, and the decision to close the survey at 7 responses

## What changed

- `docs/ux/research/survey.md` now holds the final surveys that ran 23–26 Nov: Survey A (patients), B (staff), C (administrator) and the regulator question sheet, with the question IDs that `findings.md` cites. It replaces the early 6-question draft. A note says it hasn't been checked word for word against the live Google Form, and the stakeholder table now shows how many responses each instrument got.
- New decision: [close the survey at 7 responses](../decisions/2026-12-10-close-the-survey-at-7-responses.md), and say which source carries which claim.
- Plan #29: survey and findings boxes ticked, status done.

## Why

The plan asked for 20 or more patient responses, at least 5 read aloud. We got 3 patients, 3 staff and 1 administrator, none read aloud. The decision records why we stop there and what that means for the paper. See [#29](https://github.com/ASU-MICS-2028/se-company-a-capstone/issues/29).

## Who did what

| Person | Part |
|---|---|
| Liza Aikins | Wrote the survey instruments; chose to publish them without a word-for-word check against the Form, with a note saying so; reviewed the decision |

## AI use

| Part of the change | Tool | What the AI did |
|---|---|---|
| `survey.md` | Claude Code | Copied Liza's final instruments into the repo; added the wording note, the "Got" column and the note that D5 is overtaken by the no-hashing decision |
| Decision file | Claude Code | Drafted it from `findings.md` and the interview decision |
| Plan #29 | Claude Code | Ticked the boxes and added the log line |

## How to check it

1. Open `docs/ux/research/survey.md`: question IDs A0–A14, B0–B9 and C0–C5 are all there.
2. Compare the "Got" column with "Who answered" in `docs/ux/research/findings.md`: 3, 3 and 1.
3. Run `python3 scripts/index.py --check` and `python3 -m unittest discover -s tests`.
