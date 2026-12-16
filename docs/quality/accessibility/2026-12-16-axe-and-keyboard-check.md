# Accessibility check of the board and the patient page, 16 Dec 2026 (#10)

**Who ran it:** Claude Code, for Kobina, on 16 Dec 2026. Kobina reviews the results in the PR. This is the automated and keyboard part of the [test plan's accessibility checks](../test-plan.md) (WCAG 2.2 AA). A screen-reader pass by a person is not part of it (see the end).

**How:** [`check.cjs`](check.cjs) opens the frontend on the mock API in Chromium with Playwright and runs axe-core 4.14.1 with the WCAG 2.0, 2.1 and 2.2 A and AA rules plus axe's best-practice rules. It ran twice: once on `main` (after Liza's #138 merged) and once on Kobina's #143, which restyles the same screens. Raw results: [main](results-main-2026-12-16.json), [#143](results-pr143-2026-12-16.json).

## Results

| Screen | axe violations, `main` | axe violations, #143 |
|---|---|---|
| Staff board | 0 | 0 |
| Staff board, New walk-in dialog | 0 | 0 |
| Staff board, Move up dialog | 0 | 0 |
| Staff board, Mark missed confirm | 0 | 0 |
| Patient join page | 0 | 0 |
| Patient join page, after sending an empty form (errors shown) | 0 | 0 |
| Patient ticket page | 0 | 0 |

### Labels

Every control has a name a screen reader can read, taken from the page's accessibility tree:

- The board has a "Skip to the queue" link, a `main` landmark, one `h1`, and a table with a caption, column headers and the ticket code as each row's header.
- Row buttons name their ticket ("Mark done B-004", "Move up B-006"), so a screen-reader user hears which patient a button acts on.
- The status filters are toggle buttons with `aria-pressed`, inside a group named "Show status".
- On the join page, the phone box, the travel-time radio group and the consent checkbox all have visible labels tied to the control.

### Contrast

- **On `main`, axe could not decide contrast for 110 text elements**, because they sit on a background gradient, which axe cannot measure. So contrast on `main` is not proven by this check.
- **On #143 (flat colours), axe measured every text element on all three pages and found no contrast failures.** The only undecided items were in the open dialogs: 9 one-character elements and 1 element under the dialog's backdrop. So the contrast claim holds once #143 merges.

### Keyboard only

- Tab order on the board: skip link, Live queue, Call next patient, New walk-in, the six status filters, the channel menu, then each row's buttons in order. Every focused element had a visible focus ring.
- **Call next patient works by keyboard alone**: Tab to it, press Enter, and "At desk" went from 2 to 3.
- **Escape closes** the New walk-in dialog.
- **Joining works by keyboard alone**: type the phone number, Tab to a travel band and press Space, Tab to the consent box and press Space, Tab to "Get my ticket" and press Enter. The ticket page opened.
- Sending the empty form puts focus on the phone box, the first field with an error.

### 200 % zoom

Checked as the same page at half the width (640 px instead of 1280 px). No page scrolls sideways. On the board, the queue table scrolls sideways inside its own box, which WCAG 1.4.10 allows for data tables; tabbing to a row button scrolls it into view.

## Not checked

- **A screen reader.** The test plan asks for a VoiceOver or NVDA pass on "join" and "call next". The accessible names above suggest it will work, but only a person listening can confirm it.
- **Real phones and the USSD menu.** This ran in desktop Chromium on the mock API only.
- **Staff sign in and Today's service**, which are in Joseph's open #139, not on `main`.

Screenshots of every state above are in the project's shared files (`accessibility-10/`), not in the repo, to keep it small.
