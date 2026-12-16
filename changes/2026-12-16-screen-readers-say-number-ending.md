---
title: Screen readers say "number ending 11", and the ticket pages say how to get back to a ticket
date: 2026-12-16
owner: Kobina Opei Jr.
contributors: Liza Aikins (proposals 1 and 2a in docs/ux/accessibility-proposals.md, PR #147)
issue: "#10"
pr: "#<PR number, once open>"
ai_used: yes
---

# Screen readers say "number ending 11", and the ticket pages say how to get back to a ticket

## What changed

- **Masked phone numbers have a spoken name.** On the staff board's Phone column and on the patient ticket page, a screen reader now hears "number ending 11" instead of "plus 2 3 3 2 4 star star star star star 1 1". The stars still show on screen. New: `frontend/src/lib/MaskedPhone.tsx` and `spokenPhone` in `lib/format.ts`. The `.visually-hidden` style moved from `staff.css` to `base.css` so the patient pages can use it.
- **"We can't find this ticket" no longer mentions a link.** No text message has a link, so the page now says: dial \*920\*260# on the phone you joined with and choose 2, "Check my ticket".
- **"Already in the queue" on the join page** gives the same USSD steps. The code lives in one place, `frontend/src/patient/ussd.ts` (the class's shared demo code; a real clinic would change it).

## Why

Liza's accessibility review (#6, PR #147) found both. Kobina agreed to proposals 1 and 2a on 16 Dec. Proposal 1 is ACC05 (every element has a sensible name). Proposal 2a fixes wording that sent patients to look for a link that does not exist.

## Who did what

| Person | Part |
|---|---|
| Liza Aikins | Found both problems and wrote the proposals |
| Kobina Opei Jr. | Chose which proposals to build now; reviews this PR |

## AI use

| Part of the change | Tool | What the AI did |
|---|---|---|
| Code and tests | Claude Code (Anthropic) | Wrote `MaskedPhone`, `spokenPhone`, the wording changes and five new test checks; ran the frontend tests, lint, typecheck and build |
| Browser check | Claude Code (Anthropic) | Read the pages' accessibility tree in Chromium and re-ran the axe check: 0 violations |

## How to check it

1. `cd frontend && npm ci && npm test`: all pass, including `spokenPhone.test.ts`, the ticket page test "gives the masked number words for a screen reader" and the walk-in row's accessible name.
2. `npx vite`, join on `/join`, and turn on Narrator (Ctrl+Win+Enter): "Texts go to" is read as "number ending" and two digits.
3. Open `/ticket/nope`: the page says to dial \*920\*260# and choose 2, with no mention of a link.
