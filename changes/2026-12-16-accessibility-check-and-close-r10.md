---
title: Accessibility check of the board and patient page, and R10 closed
date: 2026-12-16
owner: Kobina Opei Jr.
contributors: none
issue: "#10"
pr: "#<PR number, once open>"
ai_used: yes
---

# Accessibility check of the board and patient page, and R10 closed

## What changed

- A new [accessibility check](../docs/quality/accessibility/2026-12-16-axe-and-keyboard-check.md): axe-core found 0 WCAG A/AA violations on the staff board, its three dialogs, the join page and the ticket page, on `main` and on #143. Keyboard-only use works for "Call next patient" and for joining. The script and raw results are next to it.
- Risk R10 (Act 843) moved to Closed in the [risk register](../docs/quality/risk-register.md). Questions D3 and D6 become conditions for a real pilot.
- [Plan 10](../plans/10-frontend-screens-built-against-a-mock-of-the-api-contract.md): first two boxes ticked with the PRs that did them; the accessibility box waits for a screen-reader pass.
- Three out-of-date facts in the [ethics draft](../docs/ethics/README.md) updated: #142 is merged, the accessibility check now exists, and R10 is closed.

## Why

Plan 10's third box asks for proof that accessibility was checked. R10's trigger date (4 Dec) had passed, and the #14 draft answers its question sheet. Both were due before 18 Dec.

## Who did what

| Person | Part |
|---|---|
| Kobina Opei Jr. | Owner of #10, #14 and R10; asked for this work and reviews it |

## AI use

| Part of the change | Tool | What the AI did |
|---|---|---|
| Accessibility check | Claude Code (Anthropic) | Wrote the Playwright and axe-core script, ran it on `main` and #143, and wrote up the results |
| R10 closure | Claude Code (Anthropic) | Drafted the closing note from the #14 draft's question sheet |
| Plan 10 log and ethics draft facts | Claude Code (Anthropic) | Found the PRs behind each box and updated three stale facts |

## How to check it

1. `cd frontend && npm ci && npx vite --port 5199`
2. In another folder: `npm i @axe-core/playwright`, copy `docs/quality/accessibility/check.cjs` there, and run `node check.cjs http://localhost:5199 ./out`. Every screen should print `violations []`.
3. Open `docs/quality/risk-register.md`: R10 is under Closed.
