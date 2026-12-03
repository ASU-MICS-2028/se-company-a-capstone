---
title: Sprint 2 review and retro, Sprint 3 backlog, burndowns and board export
date: 2026-12-03
owner: Joseph Etse
contributors: none
issue: "#15"
pr: "#87"
ai_used: yes
---

# Sprint 2 review and retro, Sprint 3 backlog, burndowns and board export

## What changed

New files in `docs/scrum/`:

- `sprint-2-review-and-retro.md`: each of the 14 committed items marked done or not done, with the PR or other evidence. 21 of 41 points done (16 by the sprint end date), so the velocity is 21. What went well, what didn't, and proposed actions.
- `sprint-3-backlog.md` (30 Nov–6 Dec): 22 items, 83 points, built from the open PRs and issues and the commitments Joseph set on 3 Dec. It says plainly that it was written on 3 Dec, not at planning, and that the points are estimates.
- `burndown/`: `burndown.py` (standard library only) draws `sprint-1.svg`, `sprint-2.svg` and `sprint-3.svg` from item completion dates, with an ideal line. Sprint 1 counts closed items, because it had no estimates. The README explains the method.
- `board/2026-12-03-board-export.md`: every board item by column (Todo, In Progress, Done), with owner, milestone and open PRs, plus the two issues missing from the board.

Edited:

- `sprint-1-retro.md`: records that the retro was held with the whole team on WhatsApp (updates, then Joseph's summary); date and attendees are left for Joseph to confirm; links the rebuilt Sprint 1 burndown.

On 3 Dec, from Joseph's answers:

- The Sprint 2 review and retros so far were team-only, without the PO. The review no longer implies the PO accepted work.
- The #29 synthesis is recorded as a back-and-forth between Joseph and Micheal, not one session.
- New Sprint 3 action: hold the review with the PO, because the brief says the PO accepts work at the review.
- `plans/15-…` and `plans/3-…`: log lines; #3's "roles recorded" box ticked.

## Why

#15 needs a backlog, a burndown and a retro per sprint, and a board export. Sprint 2 ended with no review record, and Sprint 3 started with no backlog.

## Who did what

| Person | Part |
|---|---|
| Joseph Etse | Asked for the records, set the Sprint 3 commitments on 3 Dec, and reviews the files before merge |

## AI use

| Part of the change | Tool | What the AI did | What a person checked or changed |
|---|---|---|---|
| All files in this PR | Claude Code | Pulled merged PR dates, closed issues, commits and the project board with `gh`; judged each Sprint 2 item against its Done-when; wrote the review, the Sprint 3 backlog (and estimated its points), the board export, and the burndown script and charts; filled the Sprint 1 retro placeholders only where evidence exists | Joseph skimmed the draft; the changes on 3 Dec follow his answers on the PO's absence from reviews, the #29 synthesis and the Sprint 1 retro |

## How to check it

```bash
python3 docs/scrum/burndown/burndown.py   # prints "wrote sprint-1.svg, sprint-2.svg, sprint-3.svg"; asserts the numbers
gh pr list --state merged --json number,mergedAt --limit 100   # compare with the evidence column in the review
```

Open the three SVGs in `docs/scrum/burndown/` on GitHub. Sprint 2 should fall from 41 to 25 by 29 Nov and to 20 on 30 Nov.
