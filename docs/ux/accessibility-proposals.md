# Accessibility proposals (16 Dec)

**From:** Liza Aikins (#6). **To:** Kobina and Joseph (frontend and backend). **Status:** decided on 17 Dec: 1 and 2a are built; 2b, 3 and 4 come after ASERC (ACC11–ACC13); 5 is future work ([decision](../../decisions/2026-12-17-accessibility-proposals-two-now-the-rest-after-aserc.md)).

These five came out of the [accessibility list](accessibility.md) and the screen-reader notes in Figma. The priorities are my suggestion: tell me if you disagree. When one is agreed, I'll add it to the [requirements matrix](../requirements/requirements-matrix.md) and write a decision file.

| # | Proposal | Who it helps | Size | Suggested priority |
|---|---|---|---|---|
| 1 | Masked numbers get a spoken name | Screen-reader users | About 1 hour | Must |
| 2 | Getting back to your ticket | Anyone interrupted; Kwame closing the tab at work | A few hours | Must (wording), Should (button) |
| 3 | A− / A+ text size button | Low-vision users (Maame Akosua) | About half a day | Could |
| 4 | Telling a deaf patient it's their turn | Deaf or hard-of-hearing patients on button phones | Medium | Team decision |
| 5 | Voice call that reads "come now" in Twi | People who speak Twi but can't read | Large | Future work |

## 1. Masked numbers get a spoken name

**Problem.** "+233 24\*\*\*\*\*11" is read out as "plus 2 3 3 2 4 star star star star star 1 1". This happens on the ticket page ("Texts go to") and in the Phone column of the board. It breaks ACC05 (every element has a sensible name).

**Proposal.** Keep the stars for the eye and give the screen reader words. For example, hide the masked text from screen readers (`aria-hidden="true"`) and add hidden text "number ending 11" next to it. The `.visually-hidden` style is in `staff.css` today, so it would need to move to `base.css` for the patient pages.

**Done when.** A test finds "number ending 11" on the ticket page and in a board row, and the stars are hidden from screen readers.

## 2. Getting back to your ticket

**Problem.** A web patient who closes the ticket page can't easily find it again:
- The "can't find this ticket" page says "Check the link in your text message", but no text contains a link. The only text is "come now", and it is already close to 160 characters.
- Joining again with the same number is refused ("This number is already in the queue."), on purpose: one ticket per phone, and the refusal says nothing about the ticket, for privacy.
- The only way back is USSD "Check my ticket", and no page says so.

**Proposal.**
- **(a) Wording (Must).** On the "can't find" page and in the "already in the queue" message, say how to get back: "Dial \*920\*260# and choose 2, Check my ticket." (the demo's shared code; a real clinic would have its own)
- **(b) Button (Should).** After joining, remember the ticket on this phone (browser storage). When the patient opens the join page again, show "Open my ticket" at the top. Forget it once the visit is over. No extra text and no cost.

**Done when.** (a) Neither message mentions a link. (b) A test joins, reloads the join page and sees "Open my ticket" leading to the same ticket.

**To think about.** On a shared phone, the next person would see "Open my ticket". The page shows only the masked number, so that seems acceptable, but say if you disagree.

## 3. A− / A+ text size button

**Problem.** Only 18% of mobile users with disabilities in Ghana know their phone has a text magnifier ([personas](personas.md), Kwame and Maame Akosua). Zoom works (ACC08), but most people won't find it.

**Proposal.** Two small buttons, A− and A+, in the patient page header. They change the page's base text size in three steps, and the phone remembers the choice. Both buttons have names ("Smaller text", "Larger text").

**Done when.** At the largest size the join and ticket pages still fit 320 px wide with no sideways scrolling.

## 4. Telling a deaf patient it's their turn

**Problem.** When staff call a patient, they call the ticket number out loud. A web patient sees "It's your turn" on the page. A deaf patient on a button phone gets nothing at that moment.

**Two options. The team should pick one, or neither for now:**

| | A short text when called | A "now calling" screen at the desk |
|---|---|---|
| What | "Twen: it's your turn. Go to the desk now. Ticket B-015." | A page on a TV or monitor showing the last numbers called |
| Cost | One extra text per patient called | A screen at the clinic; no texts |
| Work | Small: reuse the outbox and worker (#52) | Medium: a new page reading the queue |
| Also helps | Anyone who stepped outside | Everyone in the waiting area |

## 5. Voice call that reads "come now" in Twi

**Problem.** Text in any language doesn't reach someone who speaks Twi but can't read it ([note](../../knowledge/design-for-languages-that-are-spoken-not-written.md)). Today the front desk is their route.

**Proposal.** Don't build it this term: it needs a voice provider and recorded Twi, and Twi is on hold ([decision](../../decisions/2026-12-06-adwoa-reads-short-english-menus.md)). Name it as future work in the paper's ethics and inclusion section.
