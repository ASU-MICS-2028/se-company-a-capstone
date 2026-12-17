---
title: Web patients can cancel, see changes within 10 seconds, and read their ticket at 200% zoom
date: 2026-12-17
owner: Joseph Etse
contributors: none
issue: "#30"
pr: "#176"
ai_used: yes
---

# Web patients can cancel, see changes within 10 seconds, and read their ticket at 200% zoom

## What changed

Three of the problems the simulated-users run found (#174, issues 2, 4 and 6):

- **Narrow ticket page (issue 2).** At about 180 px wide (a 360 px phone at 200% zoom) the ticket code broke across two lines, the phone number ran off the maroon card, and the progress labels ran together. Now the code shrinks (72 px down to 40 px) and stays on one line, page and card padding shrink, each summary value drops under its label when it must, and below 260 px only the current progress step shows its label (the others stay readable to screen readers). Checked with Playwright at 180, 240, 280, 320 and 360 px: no horizontal overflow, code on one line. 360 px and up look as before.
- **Check-in shown sooner (issue 4).** The ticket page polled every 30 s. It now polls every 10 s, and once more when the patient comes back to the tab. That is 6 reads a minute a page, so the limit of 120 reads a minute per address leaves room for 20 open pages behind one address (a shared clinic or family Wi-Fi).
- **Cancel on the web (issue 6).** The ticket page has "Cancel my ticket" with a confirm step in the page ("Keep my place" or "Yes, cancel"). New route `POST /web-tickets/{ticketId}/cancel` (contract v0.2.7): the ticket id is the key, as for the read, so a page can only cancel its own ticket. Waiting or notified only, as on USSD; once checked in or called the answer is 409 and the page says to ask at the desk. USSD and web now share one function, `queue.patient_cancel`, which checks the status under the ticket's lock, so a check-in that lands first is never cancelled over.

## Why

The simulated-users run (#174) for #30. The contract change has its decision: `decisions/2026-12-17-web-patients-can-cancel-and-see-changes-sooner.md`.

## Who did what

| Person | Part |
|---|---|
| Joseph Etse | Asked for the fixes |

## AI use

| Part of the change | Tool | What the AI did |
|---|---|---|
| Backend route, shared cancel function and tests | Claude Code | Wrote them and ran the backend suite (290 passed) and ruff |
| Contract v0.2.7, decision and generated types | Claude Code | Wrote the route and notes, linted the contract, regenerated `schema.d.ts` |
| Ticket page, CSS and tests | Claude Code | Wrote them, ran tsc, eslint and vitest (267 passed), and checked five widths with Playwright |
| This note | Claude Code | Wrote it |

## How to check it

- `cd backend && pytest -q tests/test_web.py`: the three cancel tests pass.
- `cd frontend && npm test -- src/patient`: the two "Cancel my ticket" tests pass.
- Open a web ticket, narrow the browser to 180 px: the code stays on one line and nothing runs off the cards.
