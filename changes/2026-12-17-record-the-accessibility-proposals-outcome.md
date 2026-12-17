---
title: Record what happened to the accessibility proposals
date: 2026-12-17
owner: Liza Aikins
contributors: Kobina Opei Jr. (answered the proposals on #147)
issue: "#6"
pr: "#<PR number, once open>"
ai_used: yes
---

# Record what happened to the accessibility proposals

## What changed

- New decision: two accessibility fixes now, the rest after ASERC.
- Requirements matrix: three new rows, ACC11 ("Open my ticket"), ACC12 (text size) and ACC13 (telling a deaf patient it's their turn), all Won't (this term) and not counted, like UST05. There is also a new source code, A11Y.
- `docs/ux/accessibility.md`:
  - The three rows that waited for #143 are now Built.
  - The masked-number fix and the "how to get back" wording are added as Built.
  - "Still missing" now uses the new IDs.
- `docs/ux/accessibility-proposals.md`: its status line points to the decision.
- Plan #6: one log line.

## Why

On #147 Kobina answered the five proposals:
- 1 and 2a are built (#149, #150).
- 2b, 3 and 4 come after ASERC.
- 5 is future work.

The proposals said agreed items get a requirement row and a decision file.

## Who did what

| Person | Part |
|---|---|
| Kobina Opei Jr. | Decided the frontend side on #147 |
| Liza Aikins | Asked for the record, checked it against Kobina's reply |

## AI use

| Part of the change | Tool | What the AI did |
|---|---|---|
| Decision, matrix rows, page updates | Claude Code (Claude Opus 5.5) | Read Kobina's reply, checked that #143, #149 and #150 are on `main`, and drafted the changes |

## How to check it

- In `docs/requirements/requirements-matrix.md`, ACC11–ACC13 sit after ACC10, and the counts table is unchanged.
- In `docs/ux/accessibility.md`, no row says "#143" or "Proposed".
- `python3 scripts/index.py --check` and `python3 -m unittest discover -s tests` pass.
