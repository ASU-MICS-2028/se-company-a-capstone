# Twɛn accessibility and inclusion

**Owner:** Liza Aikins (#6). **In Figma:** the team file, page "04 Deliver · hi-fi", section "Accessibility · screen-reader notes" ([link](https://www.figma.com/design/0GP0jfVBxCkrpufeOqn3AT/Nyansapo--Tw%C9%9Bn?node-id=103-6187)). That section shows, on six key screens, the order a screen reader reads them in and what it says.

This page answers three questions:

1. Who might find Twɛn hard to use, and what in the design helps them? (The table of needs against design choices.)
2. Which WCAG 2.2 AA points do we meet, and how do we know?
3. What is still missing?

The accessibility requirements (ACC01 to ACC10) are in the [requirements matrix](../requirements/requirements-matrix.md). This page shows where each one appears in the design.

**How sure we are.** "Built" means the code on `main` does it. We checked this on 16 Dec, and again on 17 Dec after #143, #149 and #150 merged, by reading the frontend code and the component tests, not yet with a real screen reader (see "Still missing").

## Where this comes from

In Prosit 1 two teams designed the same cafeteria app for different users: one for visually impaired students, one for students with ADHD ([Prosit 1](../../knowledge/prosit-1-inclusive-akornor-ux.md)). The lecturer's feedback is in the knowledge notes. We reused it here:

| Idea from the course | Where it shows in Twɛn |
|---|---|
| Screen-reader flow written into the design, alt text shown ([note](../../knowledge/designing-for-screen-reader-users.md)) | The screen-reader notes in Figma |
| Status as words, not colour alone ([note](../../knowledge/universal-design.md)) | Every status on the board and ticket is a word (ACC03) |
| A progress map, "you are X steps from your food" ([ADHD note](../../knowledge/designing-for-adhd-users.md)) | The ticket's four steps: Booked, Leave home, Checked in, At the desk |
| One clear path, few choices ([ADHD note](../../knowledge/designing-for-adhd-users.md)) | Joining asks two things: a phone number and a travel time |
| Interruption recovery ([ADHD note](../../knowledge/designing-for-adhd-users.md)) | Nobody has to keep watching: Twɛn texts when to leave |
| Disabilities come in combinations: check a needs matrix ([note](../../knowledge/disabilities-come-in-combinations.md)) | The table below |
| Discreet help, no stigma ([note](../../knowledge/assistive-technology-has-a-social-context.md)) | Priority patients are moved up quietly by staff, not put in a separate visible line |
| Languages that are spoken more than read ([note](../../knowledge/design-for-languages-that-are-spoken-not-written.md)) | Short plain English, numbers first, and the front desk; a voice call is future work |

## Needs against design choices

Columns are the people who might struggle. Our personas are in brackets ([personas](personas.md)). A ✓ means the design choice helps them.

**Status:** Built = on `main`. After ASERC = agreed, but Won't (this term) in the requirements ([decision](../../decisions/2026-12-17-accessibility-proposals-two-now-the-rest-after-aserc.md)).

| Design choice | ID | Status | Low vision (Maame Akosua) | Blind, uses a screen reader | Colour-blind | Easily distracted or interrupted (ADHD) | Shaky hands or keyboard only | No smartphone or no phone (Adwoa) | Reads little English (Adwoa) | Deaf or hard of hearing |
|---|---|---|---|---|---|---|---|---|---|---|
| Every status and warning is a word ("Arrived", "Late", "Text failed"), never colour alone | ACC03 | Built | ✓ | ✓ | ✓ | ✓ | | | | |
| Every control has a name, a role and a state; every field has a visible label | ACC05 | Built | ✓ | ✓ | | | ✓ | | | |
| The ticket page reads out a change by itself ("It's your turn. Go to the desk now.") | ACC07 | Built | ✓ | ✓ | | ✓ | | | | |
| Errors say what went wrong and what to do; focus jumps to the first one | ACC06 | Built | ✓ | ✓ | | ✓ | ✓ | | ✓ | |
| Contrast at least 4.5:1; works at 200% zoom and 320 px wide | ACC08 | Built | ✓ | | ✓ | | | | | |
| Everything works by keyboard with a visible focus ring; "Skip to the queue" link on the board | ACC04 | Built | | ✓ | | | ✓ | | | |
| Dialogs keep focus inside, close with Escape, and return focus to the button that opened them | ACC10 | Built | | ✓ | | ✓ | ✓ | | | |
| Buttons and chips at least 44 px | ACC09 | Built | ✓ | | | | ✓ | | | |
| Atkinson Hyperlegible font: 0 and O, 1 and l look different | ACC08 | Built | ✓ | | | | | | ✓ | |
| No animation when the phone asks for reduced motion | | Built | | | | ✓ | | | | |
| Progress map on the ticket: four steps, current one named "current step" | | Built | ✓ | ✓ | ✓ | ✓ | | | ✓ | ✓ |
| Joining asks two things on one page | | Built | ✓ | ✓ | | ✓ | ✓ | | ✓ | |
| "We'll text you when to leave": the patient doesn't have to watch the page or remember a time | FR09 | Built | ✓ | ✓ | | ✓ | | ✓ | | ✓ |
| USSD and SMS on a button phone, no data needed | ACC01 | Built | | | | | | ✓ | | ✓ |
| Desk ticket in the same queue for someone with no phone | ACC02 | Built | ✓ | ✓ | | | ✓ | ✓ | ✓ | |
| Short plain English, numbers first, under 160 characters | USE04, CON08 | Built | ✓ | ✓ | | ✓ | | ✓ | ✓ | ✓ |
| Staff move a pregnant, older or very ill patient up quietly, with the reason logged | FR16 | Built | ✓ | ✓ | | | ✓ | ✓ | ✓ | ✓ |
| Masked phone numbers are read as "number ending 11", not as stars | ACC05 | Built | | ✓ | | | | | | |
| Pages say how to get back to a ticket: "dial \*920\*260# and choose 2" | ACC06 | Built | | ✓ | | ✓ | | ✓ | | ✓ |
| "Open my ticket" button on the join page | ACC11 | After ASERC | | | | ✓ | | | ✓ | |
| A − / A+ text size button on the patient pages | ACC12 | After ASERC | ✓ | | | | | | | |

**Built for one group, useful to everyone** ([universal design](../../knowledge/universal-design.md)): the progress map, the "when to leave" text, statuses in words and short plain English. They came from the ADHD and low-vision work, but any patient on a busy morning benefits from them.

## WCAG 2.2 AA points we meet

| WCAG point | What Twɛn does | Requirement | Status |
|---|---|---|---|
| 1.1.1 Non-text content | No picture carries meaning. The logo is text. Icons sit beside a word and are hidden from screen readers. The dots and colour fades are decoration. | ACC05 | Built |
| 1.3.1 Info and relationships | Real headings, lists, a table with column headers and a hidden caption, and the travel choices grouped under their question | ACC05 | Built |
| 1.4.1 Use of colour | Status in words; the progress step is named, not only coloured | ACC03 | Built |
| 1.4.3 and 1.4.11 Contrast | Ink on white 17.3:1, muted text 6.3:1, white on maroon 9.2:1, ink on gold 7.7:1 (calculated in #138 and #143) | ACC08 | Built |
| 1.4.4 and 1.4.10 Resize and reflow | Works at 200% zoom and 320 px wide with no sideways scrolling | ACC08 | Built, to check on a phone |
| 2.1.1 and 2.1.2 Keyboard, no keyboard trap | Every action by keyboard; dialogs close with Escape | ACC04, ACC10 | Built |
| 2.4.1 Bypass blocks | "Skip to the queue" link on the staff board | ACC04 | Built |
| 2.4.3 Focus order | Focus moves to the first error, into dialogs, and to the message after each board action | ACC06, ACC10 | Built |
| 2.4.7 and 2.4.11 Focus visible, not hidden | 3 px focus ring on every control | ACC04 | Built, to check that nothing covers it |
| 2.5.8 Target size | At least 24 px everywhere; 44 px for buttons, chips and choices | ACC09 | Built |
| 3.1.1 Language of page | The page says it is English (`lang="en"`) | | Built |
| 3.3.1, 3.3.2, 3.3.3 Errors and labels | Visible labels; errors say what to fix | ACC05, ACC06 | Built |
| 4.1.2 Name, role, value | Toggle buttons say "pressed"; row buttons name their ticket ("Move up B-011") | ACC05 | Built |
| 4.1.3 Status messages | Ticket changes and board results are read out without moving the page | ACC07 | Built |

**How we know.** The component tests find buttons and fields by their role and name, as a screen reader does, so a control that loses its name fails a test (`frontend/src/**/__tests__`). The contrast ratios were calculated in #138 and #143. The screen-reader notes in Figma were written from the code.

## Still missing

The team decided on 17 Dec what to do about each gap ([decision](../../decisions/2026-12-17-accessibility-proposals-two-now-the-rest-after-aserc.md); the full [proposals](accessibility-proposals.md)). The masked-number fix and the "how to get back" wording are now built.

1. **No test with a real screen reader yet.** One run with TalkBack on Android through join, ticket and "your turn" would confirm the Figma notes.
2. **Getting back to a closed ticket page** without dialling USSD: an "Open my ticket" button (ACC11, after ASERC).
3. **Text size control (A− / A+).** Only 18% of mobile users with disabilities in Ghana know about their phone's magnifier ([personas](personas.md), Kwame). A small control would help Maame Akosua (ACC12, after ASERC).
4. **A deaf patient with a button phone at the desk.** Staff call the ticket number out loud. A patient on the web page sees "It's your turn", but a patient on USSD gets no text at that moment. A text when called, or a screen at the desk (ACC13, after ASERC; to be chosen).
5. **People who speak Twi but can't read it.** Text in any language doesn't reach them. The front desk is their route today. A voice call that reads the "come now" message is future work, and Twi is Won't for now ([decision](../../decisions/2026-12-06-adwoa-reads-short-english-menus.md)).
