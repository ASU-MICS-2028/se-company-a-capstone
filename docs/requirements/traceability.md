# Twɛn traceability matrix

**Status:** drafted by Joseph Etse; reviewed and extended by Liza Aikins on 3 Dec. Liza agreed with most of the draft, changed it where she disagreed, and added FR31, US15, US16, CON15 and the scenarios (see [what was resolved](#resolved-on-3-dec-by-liza)).

One row per requirement ID in the [matrix](requirements-matrix.md), following the [design traceability chain](../../knowledge/design-traceability-chain.md): need → requirement → screen or channel → API operation → test → diagram. The source codes are explained in the matrix's source key.

**Columns.**
- **Story:** the [user story](user-stories.md) that covers it.
- **API operation:** the `operationId` in [contract v0.2](../architecture/openapi.yaml), or v0.2.1 in [PR #80](https://github.com/ASU-MICS-2028/se-company-a-capstone/pull/80) where marked. "worker" means the outbox worker, and "board" means the staff board's own code, with no API call of its own.
- **Test:** a test that exists today, by name. "backend:" tests are in `backend/tests/`. "frontend (mock):" tests are in `frontend/src/**/__tests__/` and run against the mock API, so they prove the screen, not the backend. Where none exists: "TBD, #11".
- **Diagram:** "TBD, Eric's diagrams issue" until the use case, flowchart and sequence diagrams exist (#7).

## Functional

| ID | Story | Source | Screen or channel | API operation | Test | Diagram |
|---|---|---|---|---|---|---|
| FR01 | US01 | SCOPE, PROP §3 | USSD | `ussdCallback` | TBD, #11 | TBD, Eric's diagrams issue |
| FR02 | US02 | API | USSD | `ussdCallback` | TBD, #11 | TBD, Eric's diagrams issue |
| FR03 | US03 | SCOPE | Web: join page | `joinFromWeb` | frontend (mock): `joins the end of the same queue and returns only public fields` | TBD, Eric's diagrams issue |
| FR04 | US03 | SCOPE | Web: ticket page | `getWebTicket` | frontend (mock): `follows the ticket through the visit` | TBD, Eric's diagrams issue |
| FR05 | US06 | SCOPE, F13 | Staff board | `createTicket` | TBD, #11 | TBD, Eric's diagrams issue |
| FR06 | US01, US03 | API, WEBPHONE | USSD, web, board | `ussdCallback`, `joinFromWeb`, `createTicket` | frontend (mock): `refuses a second active ticket for the same phone (409) and says nothing about the first` | TBD, Eric's diagrams issue |
| FR07 | US01, US06 | PROP §9, A11, F12 | All channels | `getQueue` | TBD, #11 | TBD, Eric's diagrams issue |
| FR08 | US01 | SCOPE, PORT | USSD, web, board | `getQueue`, `getWebTicket`, `ussdCallback` | frontend (mock): `show every wait as a range, low before high` | TBD, Eric's diagrams issue |
| FR09 | US04 | SCOPE, OUTBOX, F2, F10 | SMS | worker | TBD, #11 | TBD, Eric's diagrams issue |
| FR10 | US04, US08 | ARRIVE, F2 | Staff board | `getQueue` (`holdUntil`) | frontend (mock): `says Late once the hold window has passed` | TBD, Eric's diagrams issue |
| FR11 | US07 | ARRIVE, F5 | Staff board | `markArrived` | frontend (mock): `Check in turns a booked patient into Arrived, keeping their place` | TBD, Eric's diagrams issue |
| FR12 | US07 | SCOPE, ARRIVE | Staff board | `callNext` | frontend (mock): `calls the first patient who has arrived, not someone still travelling` | TBD, Eric's diagrams issue |
| FR13 | US07 | API | Staff board | `markSeen` | frontend (mock): `Mark done finishes a patient at the desk` | TBD, Eric's diagrams issue |
| FR14 | US08 | SCOPE, ARRIVE | Staff board | `markNoShow` | frontend (mock): `marks missed only from notified or called` | TBD, Eric's diagrams issue |
| FR15 | US08 | PRIORITY, B6, F13 | Staff board | `recallTicket` | frontend (mock): `puts a called patient back behind everyone who is here, and logs it` | TBD, Eric's diagrams issue |
| FR16 | US09 | SCOPE, F4, F12, PRIORITY | Staff board: move-up dialog | `overridePosition` | frontend (mock): `accepts only the fixed reasons, and needs a note for a correction (422)` | TBD, Eric's diagrams issue |
| FR17 | — | API, WEBPHONE | Staff board | `cancelTicket` | TBD, #11 | TBD, Eric's diagrams issue |
| FR18 | US07, US09 | API, PROP §6 | Staff board | `listEvents` | frontend (mock): `records every staff action once, in order` | TBD, Eric's diagrams issue |
| FR19 | US14 | API, PROP §4 | Staff board: settings | `updateClinicSettings` | TBD, #11 | TBD, Eric's diagrams issue |
| FR20 | US04 | API, ARRIVE, WORDS | Staff board, SMS | `smsDeliveryReport` | frontend (mock): `warns when a "come now" text failed` | TBD, Eric's diagrams issue |
| FR21 | — | MIDNIGHT | Background | none (backend job) | TBD, #11 | TBD, Eric's diagrams issue |
| FR22 | US10 | SCOPE, F11, B7, OFFLINE | Staff board (PWA) | `callTicket` (v0.2.1), `occurredAt` on moves (v0.2.1) | TBD, #11 | TBD, Eric's diagrams issue |
| FR23 | US10 | SCOPE, OFFLINE | Staff board (PWA) | `createTicket` with `id` and `code` (v0.2.1) | TBD, #11 | TBD, Eric's diagrams issue |
| FR24 | US10 | OFFLINE | SMS, background | `listEvents` with `pending` (v0.2.1), worker | TBD, #11 | TBD, Eric's diagrams issue |
| FR25 | US10 | OFFLINE | Staff board | `Conflict` 409 on every move (v0.2.1) | TBD, #11 | TBD, Eric's diagrams issue |
| FR26 | US13 | SCOPE, F1 | Staff board, USSD, SMS | `setServiceStatus`, `getClinic` | TBD, #11 | TBD, Eric's diagrams issue |
| FR27 | — | SCOPE, PORT | API (background) | predictor port (no route) | TBD, #11 | TBD, Eric's diagrams issue |
| FR28 | — | SCOPE, PROP §3 | Background | `markArrived` (records SMS-to-check-in time) | TBD, #11 | TBD, Eric's diagrams issue |
| FR29 | US14 | SCOPE, F15, C2–C3 | Staff board: admin view | `listEvents`, `getClinic` | TBD, #11 | TBD, Eric's diagrams issue |
| FR30 | US16 | LOGIN, PROP §7 | Staff board: login | not in v0.2; login addition in #91 | TBD, #91 | TBD, Eric's diagrams issue |
| FR31 | US15 | UPDATE, PROP §4 step 4 | SMS | worker (no new route) | TBD, #11 | TBD, Eric's diagrams issue |

## Non-functional

| ID | Story | Source | Screen or channel | API operation | Test | Diagram |
|---|---|---|---|---|---|---|
| NFR01 | US01 | API, HOST; 95th percentile TBD | USSD | `ussdCallback` | TBD, #11 | TBD, Eric's diagrams issue |
| NFR02 | US07 | F5, PROP §7 | Staff board | all `board` operations | TBD, #11 | TBD, Eric's diagrams issue |
| NFR03 | — | PORT | API (background) | predictor port | TBD, #11 (speed test planned in #51) | TBD, Eric's diagrams issue |
| NFR04 | US04 | OUTBOX | SMS | worker | TBD, #11 | TBD, Eric's diagrams issue |
| NFR05 | US03, US07 | API, frontend | Board, web ticket page | `listEvents`, `getWebTicket` | frontend (mock): `after the first load, asks only for events newer than the last one it has` | TBD, Eric's diagrams issue |
| NFR06 | US10 | SCOPE, F11, PROP §6 | Staff board | `getHealth` plus the offline board | TBD, #11 and #12 | TBD, Eric's diagrams issue |
| NFR07 | — | PROP §6, HOST | USSD, web, SMS | `getHealth` | backend: `test_health_ok_with_the_real_database` (the probe only, not the target) | TBD, Eric's diagrams issue |
| NFR08 | US01, US03, US07 | API, OUTBOX, WEBPHONE | All channels | every write with `Idempotency-Key`, `ussdCallback` | frontend (mock): `with the same key twice, calls only one patient`; `gives the same ticket back when a lost answer is retried with the same key` | TBD, Eric's diagrams issue |
| NFR09 | US04 | SCOPE, OUTBOX | SMS | worker, `smsDeliveryReport` | TBD, #11 | TBD, Eric's diagrams issue |
| NFR10 | US10 | SCOPE, OFFLINE | Staff board (PWA) | `Conflict` 409 (v0.2.1) | TBD, #11 | TBD, Eric's diagrams issue |
| NFR11 | — | API, plan #12 | Monitoring | `getHealth` | backend: `test_health_ok_with_the_real_database`, `test_health_says_database_down_when_it_is_unreachable` | TBD, Eric's diagrams issue |
| NFR12 | — | SCOPE, PROP §3 | Paper | none (offline evaluation, #9) | TBD, #11 | TBD, Eric's diagrams issue |
| NFR13 | — | SCOPE, PORT | API (background) | predictor port | TBD, #11 | TBD, Eric's diagrams issue |
| NFR14 | US04 | PROP §5, PORT | USSD, web, SMS | `predictedWait` on `Ticket` | TBD, #11 | TBD, Eric's diagrams issue |
| NFR15 | — | RQ | Paper | none (simulation, #9 and #13) | TBD, #11 | TBD, Eric's diagrams issue |
| NFR16 | — | Plan #30 | Board, web | none | TBD, #11 (SUS sheet in #30) | TBD, Eric's diagrams issue |
| NFR17 | — | RETAIN (Act 843 s.24), PROP §7 | Database | none (worker clean-up) | TBD, #11 | TBD, Eric's diagrams issue |
| NFR18 | — | API | All channels | every response; `ussdCallback` logging | frontend (mock): `never hold a full phone number` | TBD, Eric's diagrams issue |
| NFR19 | US03 | WEBPHONE | Web: join page | `joinFromWeb` (429) | frontend (mock): `says so when there are too many tries (429)` | TBD, Eric's diagrams issue |

## Accessibility

| ID | Story | Source | Screen or channel | API operation | Test | Diagram |
|---|---|---|---|---|---|---|
| ACC01 | US01, US05 | SCOPE, PROP §5 | USSD, SMS | `ussdCallback`, worker | TBD, #11 | TBD, Eric's diagrams issue |
| ACC02 | US06 | PROP §9 | Staff board | `createTicket` | TBD, #11 | TBD, Eric's diagrams issue |
| ACC03 | US11 | WORDS; 1.4.1 | Staff board | board | frontend (mock): `uses the five agreed words for the normal path`; `says Text failed, so staff hold the place, even with no hold window` | TBD, Eric's diagrams issue |
| ACC04 | US11 | PROP §5; 2.1.1, 2.4.7, 2.4.11 | Board, web | board | frontend (mock): `works with the keyboard alone` (queue screen and join page) | TBD, Eric's diagrams issue |
| ACC05 | US11 | Visual Access; 4.1.2, 3.3.2 | Board, web | board | frontend (mock): `has a labelled field for everything it asks, and no health questions` | TBD, Eric's diagrams issue |
| ACC06 | US11 | Visual Access; 3.3.1, 3.3.3 | Web join page, board | board | frontend (mock): `explains every missing answer and moves focus to the first one`; `shows the API’s reason when an action is refused` | TBD, Eric's diagrams issue |
| ACC07 | US03 | Visual Access; 4.1.3 | Web ticket page | `getWebTicket` | frontend (mock): `announces the card when it changes, not the refresh time` | TBD, Eric's diagrams issue |
| ACC08 | US11 | Visual Access; 1.4.3, 1.4.11, 1.4.4, 1.4.10 | Board, web | board | TBD, #11 | TBD, Eric's diagrams issue |
| ACC09 | US11 | Visual Access; 2.5.8 | Board, web | board | TBD, #11 | TBD, Eric's diagrams issue |
| ACC10 | US11 | PROP §5; 2.4.3, 2.1.2 | Staff board | board | frontend (mock): `closes with Escape and gives focus back to the button that opened it`; `keeps Tab inside the dialog` | TBD, Eric's diagrams issue |

## Usability

| ID | Story | Source | Screen or channel | API operation | Test | Diagram |
|---|---|---|---|---|---|---|
| USE01 | US07, US13 | F5 | Staff board | all `board` operations | TBD, #11 | TBD, Eric's diagrams issue |
| USE02 | US07 | WORDS | Staff board | board (`status.ts`) | frontend (mock): `uses the five agreed words for the normal path` | TBD, Eric's diagrams issue |
| USE03 | US01, US05 | API, ENGLISH | USSD | `ussdCallback` | TBD, #11 | TBD, Eric's diagrams issue |
| USE04 | US04, US05 | PROP §5 | USSD, SMS, web | `ussdCallback`, worker, `getWebTicket` | TBD, #11 | TBD, Eric's diagrams issue |
| USE05 | US01, US02, US03 | F10, SCOPE, PARITY | Web ticket page, USSD | `getWebTicket`, `ussdCallback` | frontend (mock): `is the start of the expected range minus the top of the travel band`; `says leave now once the text has gone out, with the hold time` | TBD, Eric's diagrams issue |
| USE06 | US08 | ARRIVE | Staff board | `markNoShow` | frontend (mock): `Mark missed asks first, and Keep changes nothing` | TBD, Eric's diagrams issue |
| USE07 | — | WCAG 2.2; 3.3.7 | Web join page | `joinFromWeb` | TBD, #11 | TBD, Eric's diagrams issue |

## Security and privacy

| ID | Story | Source | Screen or channel | API operation | Test | Diagram |
|---|---|---|---|---|---|---|
| SEC01 | — | PROP §7, §9 | All channels | `joinFromWeb`, `createTicket`, `ussdCallback` | frontend (mock): `has a labelled field for everything it asks, and no health questions` | TBD, Eric's diagrams issue |
| SEC02 | — | API | Board, web | every `Ticket` and `PublicTicket` | frontend (mock): `shows phones masked, and "No phone" for walk-ins without one` | TBD, Eric's diagrams issue |
| SEC03 | US09 | PRIORITY | Staff board only | `overridePosition`, `listEvents` | frontend (mock): `a web ticket is a valid PublicTicket, with no extra fields` | TBD, Eric's diagrams issue |
| SEC04 | US03 | WEBPHONE | Web join page | `joinFromWeb` (409) | frontend (mock): `refuses a second active ticket for the same phone (409) and says nothing about the first` | TBD, Eric's diagrams issue |
| SEC05 | US03 | WEBPHONE | Web ticket page | `getWebTicket` | frontend (mock): `answers 404 for USSD and desk tickets, so only web tickets have a public page` | TBD, Eric's diagrams issue |
| SEC06 | US16 | API, LOGIN | Staff board | all `staffToken` operations | TBD, #91 | TBD, Eric's diagrams issue |
| SEC07 | US09 | SCOPE, F12 | Board, event log | `listEvents` | frontend (mock): `logs who moved whom, why, and from where to where` | TBD, Eric's diagrams issue |
| SEC08 | — | API | Gateway | `ussdCallback`, `smsDeliveryReport` | TBD, #11 | TBD, Eric's diagrams issue |
| SEC09 | US03 | WEBPHONE | Web join page | `joinFromWeb` | frontend (mock): `refuses a badly formed request (422)` | TBD, Eric's diagrams issue |
| SEC10 | — | HOST | All channels | all | TBD, #11 | TBD, Eric's diagrams issue |
| SEC11 | — | PORT | API (background) | predictor port | TBD, #11 | TBD, Eric's diagrams issue |
| SEC12 | US03, US04 | PROP §9, NOTICE | Web join page, SMS | join page, worker | TBD, #11 | TBD, Eric's diagrams issue |

## User-specific

| ID | Story | Source | Screen or channel | API operation | Test | Diagram |
|---|---|---|---|---|---|---|
| UST01 | US01, US04 | SCOPE, F2, F10 | USSD, web, desk | `ussdCallback`, `joinFromWeb`, `createTicket` | TBD, #11 | TBD, Eric's diagrams issue |
| UST02 | US06 | F13, B9 | Staff board | `createTicket` | frontend (mock): `have unique codes like B-001` | TBD, Eric's diagrams issue |
| UST03 | US06, US09 | F4 | Staff board | `createTicket`, `overridePosition` | TBD, #11 | TBD, Eric's diagrams issue |
| UST04 | US11 | F14, B8 | Staff board | board | TBD, #11 | TBD, Eric's diagrams issue |
| UST05 | — (retired, Won't) | ENGLISH, A14 | USSD, SMS | none | none | TBD, Eric's diagrams issue |
| UST06 | US12 | F8 | SMS | worker | TBD, #11 | TBD, Eric's diagrams issue |
| UST07 | US04, US08 | ARRIVE, WORDS | Board, SMS | `smsDeliveryReport`, `getQueue` | frontend (mock): `set no hold window when the text failed (it counts from sending)` | TBD, Eric's diagrams issue |

## Constraints

| ID | Checked by |
|---|---|
| CON06 | backend: `test_app_serves_only_routes_the_contract_lists` |
| CON01–CON05, CON07–CON14 | Review, not tests. TBD, #11 |

## Open questions

For Liza to settle. "Weak evidence" means the requirement rests on one or two people, or on our own design goal.

### Resolved on 3 Dec by Joseph

1. **Joining by SMS.** No. SMS is outbound notifications only; patients cannot interact with the platform by SMS (CON13, CON11). No new contract route.
2. **Phone retention.** Delete or null phone numbers 30 days after the ticket's service day. Keep ticket and event history without phone numbers, behind access control (NFR17). Act 843 s.24 forbids keeping the number longer than the purpose needs, and the purpose ends with the visit. See the [retention decision](../../decisions/2026-12-03-keep-phone-numbers-30-days-then-remove-them.md) (proposed). Tell #14 (ethics) and PR #62 (OQ8 said 7 days).
3. **Staff login.** Role-based, with one seeded account per role instead of pre-made tokens (FR30, SEC06, CON09). See the [login decision](../../decisions/2026-12-03-role-based-staff-login-with-seeded-accounts.md) (proposed) and [#91](https://github.com/ASU-MICS-2028/se-company-a-capstone/issues/91). The API shape is the backend owner's choice.
4. **Twi (UST05, US12).** English only. No survey patient chose Twi (A14), so it is a possible future feature, not a Should (CON11). See the [English-only decision](../../decisions/2026-12-03-english-only-twi-is-a-future-feature.md) (proposed). US12 now covers only the clinic's name in texts.
5. **Screen-reader nurse (US11).** No participant had a visual impairment, so no story claims one. US11 is now a general accessibility story. The WCAG 2.2 AA basics stay (ACC03–ACC10, CON14), because such users exist whether or not we met them.
6. **The 2 s USSD target (NFR01).** To be measured (TBD), not a committed target. The 10 s provider limit stays.

### Resolved on 3 Dec by Liza

1. **Purpose notice (SEC12).** Must. The web join page says what the number is for and when it is removed, and the first text each patient gets says it in one sentence. No extra USSD screen. See the [purpose notice decision](../../decisions/2026-12-03-purpose-notice-on-the-web-page-and-in-the-first-text.md) (proposed).
2. **The "Called" step.** Follow the contract: `called` means at the desk, and the board shows five words. A called patient who doesn't come is handled by Recall (FR15) or Mark missed (FR14), so no grace timer is needed.
3. **Re-prediction texts (FR31, US15).** Kept, as a Should. A patient gets an update text whenever their expected start moves by 15 minutes or more, from any cause, and none after the "come now" text. Every small change would mean 20 to 40 texts per patient, because the time is recomputed after every consultation. See the [update text decision](../../decisions/2026-12-03-text-patients-when-their-time-moves-15-minutes.md) (proposed).
4. **Hashed numbers (CON15).** Dropped. Numbers are removed after 30 days (NFR17), and the statistics need no numbers. See the [decision](../../decisions/2026-12-03-remove-phone-numbers-instead-of-hashing-them.md) (proposed).
5. **USSD and button phones (FR01, ACC01, US05).** Stay Must. Not finding button-phone users in an online survey does not mean the clinic has none: an online form can only reach people with a smartphone and data. Button-phone users get everything smartphone users get; the one gap (the leave-home time, web only) is closed in USE05. See the [parity decision](../../decisions/2026-12-03-button-phones-get-everything-smartphones-get.md) (proposed). The case rests on the literature and the proposal as well, and the paper says so.
6. **Other weak evidence.** Service status (FR26), the admin numbers (FR29), the chit code (UST02) and desktop-first (UST04) keep their priorities. Each rests on few people, and the "Weak evidence" list below stays so the paper can say so.
7. **The USSD language screen (USE03).** With English only, the contract's first screen ("1 English, 2 Twi") asks nothing useful. USE03 now counts three screens. Dropping the screen changes the contract, so it is the backend owner's decision (#8).
8. **FR17 (staff cancel)** was linked to US02, which is the patient cancelling by USSD. It now has no story, like FR21.

### Still open (not requirements decisions)

- **The daily ticket ceiling** (999, 900 or 9999): Joseph decides; see "Where the sources disagree", item 5.
- **The start-of-day service time** (17.5 or 5 minutes): the predictor and data owners decide; item 6.

### Where the sources disagree

Items 1–4 were settled on 3 Dec; see above.

1. **Purpose notice.** The proposal (§9, Act 843) promises a purpose notice on the first USSD screen. The contract's USSD menu has none, and adding a screen costs characters. SEC12 is a Should until decided.
2. **The "Called" step.** The prototypes show a separate "Called" step with a grace timer; the contract has none ([status words decision](../../decisions/2026-11-27-staff-board-status-words.md)). USE02 follows the contract.
3. **Re-prediction texts.** The proposal's use case (§4, step 4) texts a new estimate when staff numbers change. The scope cut doesn't list it, so this draft leaves it out.
4. **Hashed numbers.** The proposal (§7) promises hashed numbers for analytics. The contract says nothing about hashing. (The login half of this question is resolved above.)
5. **The daily ticket ceiling.** Not decided. v0.2 allows 999 cloud codes; v0.2.1 (PR #80, open) cuts it to 900. CON10 assumes #80 merges. Joseph is considering 9999 a day. That would change the code format (now 3 digits) and the offline range B-901–999 in #77, #80 and #84. Nothing here changes until he decides.
6. **The start-of-day service time.** The backend default is 17.5 minutes (F9); the generator uses Obuasi's 5 minutes (PR #72's open question). It changes the predictions behind FR08 and NFR14.
7. **Where the bottleneck is.** Techiman says records (literature); our staff say the doctor (F9, n = 3). No requirement changes, but the paper should say which it models.
8. **Proposed, not accepted.** FR10, FR15, FR16, SEC03–SEC05 and UST07 rest on decisions still marked *proposed* (arrival order, web phones, priority and recall, status words). FR30, SEC06, CON09, NFR17 and UST05 rest on the three proposed decisions of 3 Dec. FR22–FR25 rest on PR #80, and NFR15 on PR #79, both open.

### Weak evidence

1. **USSD and button phones (FR01, ACC01, US05).** All three survey patients had smartphones and answered online; none were read aloud. The case for USSD rests on the literature and the proposal, not our research.
2. **Service status (FR26).** Two interviews at one low-volume health centre (F1).
3. **Admin numbers (FR29, US14).** One administrator (F15).
4. **Chit code and desktop-first (UST02, UST04).** Three staff each (F13, F14).
5. **Numbers this draft proposed.** The 500 ms board target (NFR02), 10 s SMS hand-over (NFR04), 75% inside the range (NFR14) and the 99.8% and 96% availability figures (NFR06, NFR07) are suggestions. The availability figures come from the proposal's assumed component values; #12 will measure them.
6. **The "come now" buffer (FR09).** The scope cut says "a fixed buffer", but no source sets its value.
