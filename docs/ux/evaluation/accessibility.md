# Automated accessibility check

Part of the usability evaluation for [#30](https://github.com/ASU-MICS-2028/se-company-a-capstone/issues/30). Summary and limits in the [README](README.md).

**Run by:** Claude Code (an AI), 16 Dec 2026, on `main` at `004ba77`, against the in-memory mock API. **Tools:** axe-core 4.14.1 injected into each page by Playwright (playwright-core 1.66, headless Chromium), plus target sizes and sideways scrolling measured in the same pages, and contrast ratios calculated from `frontend/src/styles/tokens.css`. The script is [scripts/review.mjs](scripts/review.mjs).

An automatic checker finds only part of the WCAG problems (often quoted as about a third). Zero violations here means "nothing axe can detect", not "accessible". Nobody used a screen reader, a switch or a magnifier for this check.

## axe-core results

Rule sets: `wcag2a`, `wcag2aa`, `wcag21a`, `wcag21aa`, `wcag22aa` and `best-practice`. Each row is one page state, scanned after it had finished drawing.

| Page state | Screenshot | Violations | Rules passed | Needs review |
|---|---|---|---|---|
| Web join, empty | `web-01-join.png` | 0 | 30 | 0 |
| Web join, with all three errors | `web-02-join-errors.png` | 0 | 30 | 0 |
| Web ticket, just joined | `web-03-ticket-new.png` | 0 | 26 | 0 |
| Web ticket, waiting | `web-04-ticket-waiting.png` | 0 | 26 | 0 |
| Web ticket, texted to come ("Leave now") | `web-04-ticket-notified-leave-now.png` | 0 | 26 | 0 |
| Web ticket, checked in | `web-07-ticket-checked-in.png` | 0 | 26 | 0 |
| Web ticket, your turn | `web-04-ticket-called-your-turn.png` | 0 | 24 | 0 |
| Web ticket, seen | `web-04-ticket-seen.png` | 0 | 24 | 0 |
| Web ticket, not found | `web-04-ticket-not-found.png` | 0 | 21 | 0 |
| Staff sign-in | `staff-01-sign-in.png` | 0 | 28 | 0 |
| Staff board | `staff-03-board.png` | 0 | 46 | 0 |
| Today's service dialog | `staff-04-todays-service-away.png` | 0 | 47 | 0 |
| Move-up dialog | `staff-06-move-up.png` | 0 | 47 | 0 |
| Walk-in dialog | `staff-08-walk-in-online.png` | 0 | 48 | 0 |
| Staff board, offline | `staff-11-offline-board.png` | 0 | 46 | 0 |
| Staff board, conflict listed | `staff-14-conflict-listed.png` | 0 | 46 | 0 |
| Board open in another tab | `staff-13-other-tab.png` | 0 | 35 | 0 |

**By impact:** critical 0, serious 0, moderate 0, minor 0, across 17 page states. Not scanned: the "mark missed" confirmation (it is two buttons in a table row, covered by the board scan's rules but not scanned in that state), the cancelled and missed web tickets (the mock has no web ticket in either state), and the sign-in error state.

## Contrast spot checks

WCAG 2.2 AA asks 4.5:1 for normal text, 3:1 for large text (24 px, or 18.7 px bold) and for the edges of controls (ACC08). Ratios calculated with the WCAG formula from the token colours. They match the numbers in the token file and in #143.

| Pair | Where | Ratio | Passes |
|---|---|---|---|
| Ink `#22181a` on white | Body text | 17.3:1 | Yes |
| Muted `#6b5c5f` on white | Hints, labels, "joined 20:15" | 6.3:1 | Yes |
| Muted on the page `#f8f5f5` | Updated time, sidebar notes | 5.8:1 | Yes |
| Muted on gold row `#fcf1d9` | "joined" under the patient at the desk | 5.6:1 | Yes |
| White on maroon `#8a1c2b` | Main buttons, ticket summary card | 9.2:1 | Yes |
| Ink on gold `#e0a21b` | "Call next patient" | 7.7:1 | Yes |
| Gold on maroon | The "3 checked in" count (52 px, large text) | 4.1:1 | Yes, as large text only |
| Gold button edge on the maroon card | "Call next patient" against its card | 4.1:1 | Yes (3:1 for controls) |
| Maroon on white | Ghost buttons, "Text failed" | 9.2:1 | Yes |
| White on ink | Offline bar | 17.3:1 | Yes |
| Field border `#6b5c5f` on white | Text inputs, radio rings | 6.3:1 | Yes |
| Line `#e6dcdd` on white | Edges of the radio cards on the join page | 1.3:1 | Not needed: the radio ring inside each card is the control and has 6.3:1 |
| Gold edge on the page | Edge of the "when to leave" card | 2.1:1 | Not needed: decoration; the card's text carries the meaning |

The gold count on maroon would fail if it were ever made smaller than large text. Keep it at large-text size.

## Target sizes

The house rule from #143 (Kobina's flat-design decision of 16 Dec) is that every tap target is at least 44 × 44 CSS px. WCAG 2.2's own minimum (2.5.8, our ACC09) is 24 × 24. Measured on every visible button, link, input and select:

| Element | Size | Under 44 px | Under 24 px |
|---|---|---|---|
| Consent checkbox, web join | 26 × 26 | Yes | No |
| Checkboxes on the board ("This is the front desk", "Prescriber in today", "They'll wait away") | 22 × 22 | Yes | Yes, but the whole label is clickable, which WCAG counts as a larger target |
| "Sign out" in the sidebar | 80 × 36 | Yes | No |
| "Skip to the queue" (only shows on keyboard focus) | 150 × 43 | Just | No |
| Every other button, chip, select and radio card | 44 px or more | No | No |

These are finding F26 in the [heuristic review](heuristic-review.md).

## Reflow and zoom (ACC08)

| Check | Result |
|---|---|
| Web ticket page at 320 px wide | No sideways scrolling (`web-05-ticket-320px.png`) |
| Web join page at 200% zoom (a 390 px phone shown at half the width) | No sideways scrolling, every field still labelled (`web-06-join-200pc-zoom.png`) |
| Staff board at 1440 px | No sideways scrolling |

The staff board was not checked at narrow widths or at 200% zoom: it is built for a desk laptop (B8, F14), and its table scrolls sideways by design when it can't fit.

## Keyboard and screen-reader basics (read from the code, partly seen)

| Requirement | What was checked | Result |
|---|---|---|
| ACC04 visible focus | First Tab on the join page | A clear maroon ring on the phone field (`web-08-join-keyboard-focus.png`) |
| ACC04 keyboard only | Board order in code | "Call next patient" is first in the tab order; a "Skip to the queue" link starts the board |
| ACC05 names | axe `button-name`, `label` rules; code | Pass. Row buttons carry the ticket ("Check in B-011") |
| ACC06 errors | Join page and sign-in | Each error is in words, tied to its field, and focus moves to the first one |
| ACC07 announce changes | Code | The web ticket's status card is an `aria-live` region; the board's result line and offline bar are `role="status"` |
| ACC10 dialogs | Code; the script closed the move-up and walk-in dialogs with Escape | Focus stays inside (code), Escape closes (seen), focus goes back to the opening button (code) |

None of this was tried with a real screen reader (NVDA, VoiceOver or TalkBack). That is the main gap, and the [user-test protocol](user-test-protocol.md) doesn't cover it either.

## USSD and SMS

USSD and SMS are outside WCAG. What we could check from the code: every screen is 160 GSM characters or fewer (a test renders the longest cases), only GSM-safe characters are used ("Twen", not "Twɛn"), and numbers come first (USE04). Whether a person with low vision can read them depends on the phone, which this review couldn't test.
