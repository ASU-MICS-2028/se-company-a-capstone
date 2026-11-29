---
title: "Patient web page: join today's queue, then a ticket page that says when to leave"
date: 2026-11-27
owner: Kobina Opei Jr.
contributors: none
issue: "#10"
pr: "#68"
ai_used: yes
---

# Patient web page: join today's queue, then a ticket page that says when to leave

## What changed

- **`/join`**, built from prototype P03 but cut to what contract v0.2 supports:
  - the phone number, which accepts `024 400 0111`, `0244000111` or `+233…` and is sent as `+233…`
  - "How long does it take you to get here?" with four choices
  - a one-line consent
  - EN / Twi in the corner, which sets the language of the texts
  - no login, and no health questions
- **`/ticket/:id`** (P05, P06, P11 to P13):
  - while waiting, a big **"Leave home around HH:MM"**: the start of the expected range minus the top of the travel band, so a patient who follows it arrives early, not late. No count of people ahead (team decision, 27 Nov).
  - then "Leave now" (with the time the place is held), "You're checked in", "Go to the desk now", "You've been seen", "You missed your turn", or "Cancelled"
  - it refreshes every 30 s, as the contract asks, and stops once the visit is over. If a refresh fails, it keeps the last ticket and says so.
- **"Leave now" waits for the text:** if the leave time has passed but the come-now text hasn't gone out yet, the page says "Leave soon" and "We'll text you the moment it's time to leave". "Leave now" shows only once the ticket is `notified`, so the page and the phone always say the same thing (Kobina's decision, 29 Nov, answering Joseph's review).
- **Safe to retry:** one idempotency key per filled-in form. If the answer is lost, pressing the button again returns the same ticket, not a second one, and the error message says so.
- **Errors in plain words:** the phone already has a ticket (409, using the contract's own wording), too many tries (429), no connection.
- **Mock:** `joinFromWeb` and `getWebTicket`. Full phone numbers stay inside the mock and never appear on a ticket. A USSD or desk ticket id answers 404.
- **Colour:** white text on ember `#D9480F` is only 4.3:1, which fails WCAG AA for normal text. So the "Leave now" card uses a slightly darker ember, `#C2410C` (5.2:1). It is a new token, `--color-urgent-strong`.

Left out because the contract doesn't support them yet: booking another day, the 2-week calendar, choosing a service, the SMS code, "Find my booking", "I've arrived" by the patient (staff check patients in), and "Rejoin". Twi screens wait for a translator. The toggle already sets the language of the texts, which falls back to English until the Twi templates exist.

## Why

Step 5 of the #10 plan. The scope cut keeps one patient web page: join, then ticket status.

## Who did what

| Person | Part |
|---|---|
| Kobina Opei Jr. | Owns #10 and the patient-flow decisions (travel time, no people-ahead count, English default with a toggle), reviews and merges |

## AI use

| Part of the change | Tool | What the AI did | What a person checked or changed |
|---|---|---|---|
| Join and ticket pages, styles | Claude Code | Built them from the P03, P05, P06 and P11 to P13 prototypes, cut to contract v0.2 | Claude ran the join form and ticket page at phone size (three plain errors, then ticket B-015 with a leave time); Kobina reviewed the results and screenshots |
| Leave-time rule | Claude Code | Proposed "start of the range minus the top of the band" | Claude ran two travel choices on the same queue and the times matched the rule; Kobina reviewed the results and screenshots |
| Mock patient endpoints | Claude Code | Wrote them from the contract's `joinFromWeb` and `getWebTicket` | Claude ran the page and the mock: only the masked phone number shows, and no count of people ahead; Kobina reviewed the results and screenshots |
| Review fixes from Joseph's review | Claude Code | Focus now moves after the errors are drawn, and goes to the checkbox or the first travel choice when that is the only problem. Removed the hidden focus outline. The ticket page keeps the travel band on the phone, by ticket id, so a text-message link without `?band=` still shows the leave time. Only the band is kept, never the number. Polling stops after "not found". The status card is a polite live region, and the "Updated" line is no longer announced. Ticket numbers in the mock only go up. Test phone numbers use the contract's `+233244000111` style. Each fix has a test that fails without it. | Claude ran each fix against Joseph's review in the browser and the code. The text-message link case was covered by its test only, since the mock resets on reload; Kobina reviewed the results and screenshots |
| Tests (45 new, 114 in all) | Claude Code | Wrote tests for phone parsing, the leave time, every ticket state, 409, 429, a lost answer and keyboard-only use | Claude ran lint, typecheck, tests (114 passed, 4 skipped) and build, all clean; Kobina reviewed the results and screenshots |
| Contrast fix | Claude Code | Measured the contrast and picked the darker ember | Claude ran the contrast numbers again: 4.30:1 for the old ember, 5.18:1 for the new one; Kobina reviewed the results and screenshots |
| "Leave soon" until the text goes out | Claude Code | Changed the waiting card and its test. Checked the test fails without the change | Kobina decided the behaviour (29 Nov). Claude ran lint, typecheck, tests (114 passed, 4 skipped) and build, all clean |
| Travel band from the ticket, Ghana numbers only | Claude Code | Eric added `travelBand` to `PublicTicket` (f8cadd0 on #55), so the ticket page now reads it from the ticket. That replaces the band kept on the phone and the `?band=` link, so nothing is stored on the phone any more. The mock's web join takes `+233` numbers only, as the contract now says. The contract test now passes against #55. | Claude ran a +44 number (refused, focus on the phone field), joined and opened the ticket with no `?band=` (leave time shown; storage holds only the language), the contract tests against #55 (4 passed) and the suite (121 passed, 4 skipped); results and screenshots are in the team's check-results file for Kobina to review |

## How to check it

```bash
cd frontend
npm ci
npm run lint && npm run typecheck && npm test && npm run build
npm run dev   # open http://localhost:5173/join on a phone-sized window
```

Tests end with `121 passed | 4 skipped`. On the page: press "Get my ticket" with nothing filled in and three plain messages appear, with focus on the phone field. Fill it in, choose "Under 15 min", tick the box and send: you get a ticket like `B-015` and "Leave home around HH:MM".
