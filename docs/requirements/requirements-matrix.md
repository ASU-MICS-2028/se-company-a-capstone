# Twɛn requirements matrix

**Status:** drafted by Joseph Etse; reviewed and extended by Liza Aikins on 3 Dec. Liza agreed with most of the draft, changed it where she disagreed, and added FR31, US15, US16, CON15 and the scenarios (see [what was resolved](traceability.md#resolved-on-3-dec-by-liza)).
**Format:** the team's Prosit 1 format ([six classes](../../knowledge/akornor-requirements-matrix-in-six-classes.md), [IDs](../../knowledge/labelling-requirements-with-ids.md), [MoSCoW](../../knowledge/moscow-prioritisation.md)). Accessibility is judged against WCAG 2.2 AA.
**Used by:** [user stories](user-stories.md), [traceability](traceability.md), the test plan (#11), the diagrams (#7) and the paper (#13).

Each row has the ID, the need in the user's words, the requirement ("The system shall…"), a MoSCoW priority, the source it comes from, and the screen, channel or WCAG criterion it belongs to. People are named by **user role** (patient, nurse, records staff, administrator). The personas are #6's work.

## Where the priorities come from

The [scope cut](../../decisions/2026-11-23-cut-scope-to-fit-milestone-2.md) (accepted 29 Nov) sets Must, Should, Could and Won't. A requirement it doesn't name takes the priority of the Must item it serves, and the row says so ("Must, part of board v1"). Nothing here changes a priority the scope cut set, except Twi: Joseph moved it to Won't on 3 Dec ([English only](../../decisions/2026-12-03-english-only-twi-is-a-future-feature.md), proposed). Liza added two things the scope cut does not mention: update texts when the expected time moves (FR31, Should) and the purpose notice as a Must (SEC12).

## Source key

| Code | Source |
|---|---|
| F1–F15, A1–A14, B1–B9, C1–C3 | [User research findings](../ux/research/findings.md): findings and survey questions |
| SCOPE | [Cut the scope to fit Milestone 2](../../decisions/2026-11-23-cut-scope-to-fit-milestone-2.md) |
| ARRIVE | [Patients arrive before they are called](../../decisions/2026-11-24-patients-arrive-before-they-are-called.md) |
| WEBPHONE | [Treat web phone numbers as unverified](../../decisions/2026-11-24-treat-web-phone-numbers-as-unverified.md) |
| PRIORITY | [Fixed priority reasons and recall](../../decisions/2026-11-28-fixed-priority-reasons-and-recall-after-a-missed-call.md) |
| WORDS | [Staff board status words](../../decisions/2026-11-27-staff-board-status-words.md) |
| MIDNIGHT | [Close open tickets at midnight](../../decisions/2026-11-30-close-open-tickets-at-midnight.md) |
| OUTBOX | [Outbox worker](../../decisions/2026-11-24-outbox-worker-is-a-separate-polling-process.md) (idempotency key, at least once) |
| API | [Contract v0.2](../architecture/openapi.yaml), including its "Safe to repeat" rules for `Idempotency-Key` |
| OFFLINE | Contract v0.2.1, [PR #80](https://github.com/ASU-MICS-2028/se-company-a-capstone/pull/80) (open): offline board additions |
| PROP | [Proposal draft](../proposal/drafts/twen-clinic-queue.md), by section (§) |
| RQ | Proposed research question, [PR #79](https://github.com/ASU-MICS-2028/se-company-a-capstone/pull/79) (open) |
| PORT | [Predictor interface](../architecture/predictor-interface.md) |
| DM | Data model draft, [PR #62](https://github.com/ASU-MICS-2028/se-company-a-capstone/pull/62) (open), by open question (OQ) |
| HOST | [Hosting decision](../../decisions/2026-11-24-dev-tunnel-and-an-always-on-free-demo-host.md) |
| RETAIN | [Keep phone numbers 30 days, then remove them](../../decisions/2026-12-03-keep-phone-numbers-30-days-then-remove-them.md) (proposed), citing Act 843 s.24 |
| LOGIN | [Role-based staff login with seeded accounts](../../decisions/2026-12-03-role-based-staff-login-with-seeded-accounts.md) (proposed) |
| ENGLISH | [English only; Twi is a future feature](../../decisions/2026-12-03-english-only-twi-is-a-future-feature.md) (proposed) |
| JOSEPH | Joseph's answers to the open questions, 3 Dec |
| LIZA | Liza's review of this draft, 3 Dec (see [traceability](traceability.md#resolved-on-3-dec-by-liza)) |
| UPDATE | [Text patients when their expected time moves by 15 minutes or more](../../decisions/2026-12-03-text-patients-when-their-time-moves-15-minutes.md) (proposed) |
| NOTICE | [Purpose notice on the web join page and in the first text](../../decisions/2026-12-03-purpose-notice-on-the-web-page-and-in-the-first-text.md) (proposed) |
| PARITY | [Button phones get everything smartphones get](../../decisions/2026-12-03-button-phones-get-everything-smartphones-get.md) (proposed) |
| NOHASH | [Remove phone numbers instead of hashing them](../../decisions/2026-12-03-remove-phone-numbers-instead-of-hashing-them.md) (proposed) |
| A11Y | [Accessibility proposals: two fixes now, the rest after ASERC](../../decisions/2026-12-17-accessibility-proposals-two-now-the-rest-after-aserc.md) |

## Functional (FR): what must the system do?

| ID | User need | Requirement | Priority | Source | Screen, channel or WCAG |
|---|---|---|---|---|---|
| FR01 | "Give me a place in the queue from any phone." | The system shall issue a ticket through the USSD menu after the patient picks a travel band, and end the session with the ticket code, position and expected time range. | Must | SCOPE, API `ussdCallback`, PROP §3 | USSD |
| FR02 | "Tell me where I am, and let me cancel." | The system shall let a patient check their active ticket (code, position, time range) and cancel it from the USSD menu. | Must | API `ussdCallback` | USSD |
| FR03 | "Let me or my companion join from a smartphone." | The system shall issue a ticket from the patient web page from a phone number and a travel band, with no login, in the same queue as USSD and desk tickets. | Must | SCOPE (web ticket), API `joinFromWeb` | Web: join page |
| FR04 | "Show me my ticket after I join on the web." | The system shall give each web ticket a status page, reached by a private link, that shows the code, status, position, time range and when to leave home. | Must | SCOPE, API `getWebTicket` | Web: ticket page |
| FR05 | "I have no phone, but I'm here." | The system shall let staff issue a desk ticket with or without a phone number. A desk ticket starts as arrived, unless the patient leaves and is texted to come back. | Must | SCOPE, F13, API `createTicket` | Staff board: new ticket |
| FR06 | "One person, one place." | The system shall allow at most one active ticket per phone number per clinic, whichever channel issued it. Dialling USSD again returns the existing ticket. | Must | API conventions, WEBPHONE | USSD, web, staff board |
| FR07 | "Phone joiners shouldn't jump the line." | The system shall put tickets from all three channels into one queue in the order they were issued. | Must | PROP §9, A11, F12 | All channels |
| FR08 | "How long will I wait?" | The system shall show every active ticket's predicted wait as a range of clock times, from the naive or M/M/c predictor, through the API. | Must | SCOPE, PORT, PROP §5 | USSD, web ticket page, staff board |
| FR09 | "Tell me when to leave so I'm not on the bench all day." | The system shall send a "come now" SMS when the predicted wait falls to the top of the patient's travel band plus a fixed buffer, through an outbox table and one worker, with an idempotency key per message. | Must | SCOPE, OUTBOX, F2, F10 | SMS |
| FR10 | "Don't drop me because the trotro was slow." | The system shall hold a notified patient's place until `holdUntil` (time the SMS was sent, plus the top of the travel band, plus the clinic's grace minutes), then show the ticket as late. The system shall never mark a no-show by itself. | Must, part of the "come now" SMS | ARRIVE, F2, PROP §4 step 6 | Staff board |
| FR11 | "Check people in with one tap." | The system shall let staff mark a ticket arrived in one tap, keeping its place in calling order. | Must, part of board v1 | ARRIVE, F5 | Staff board |
| FR12 | "Call the next person who is actually here." | The system shall call the first arrived ticket in calling order. Tickets ahead of it that are still travelling keep their place. | Must | SCOPE (board v1), ARRIVE, API `callNext` | Staff board |
| FR13 | "Mark the consultation done." | The system shall let staff mark a called ticket seen, which closes it. | Must, part of board v1 | API `markSeen` | Staff board |
| FR14 | "I decide when someone has not come." | The system shall let staff mark a notified or called ticket as a no-show, and only staff. | Must | SCOPE (board v1), ARRIVE | Staff board |
| FR15 | "If they stepped out, call them again later." | The system shall let staff recall a called ticket, putting it behind every ticket that is arrived at that moment. | Must, part of board v1 | PRIORITY, B6, F13 | Staff board |
| FR16 | "Emergencies and priority patients must go first, by our rules." | The system shall let staff move a ticket ahead only with a reason from a fixed list (pregnant, older person, disability, emergency, correction), and log who did it. A correction needs a note. | Must | SCOPE (override, logged), F4, F12, PRIORITY | Staff board: move-up dialog |
| FR17 | "Remove a ticket made by mistake." | The system shall let staff cancel a waiting, notified or arrived ticket. | Must, part of board v1 | API `cancelTicket`, WEBPHONE | Staff board |
| FR18 | "Who did what, and when?" | The system shall append an event to the clinic's event log for every state change, and the board shall refresh from that log. | Must, part of board v1 | API conventions, PROP §6 | Staff board (background) |
| FR19 | "Fewer staff today means longer waits." | The system shall let staff set the number of staff on duty, and recompute predicted waits from it. | Must, part of the predicted wait | API `updateClinicSettings`, PROP §4 step 4 | Staff board: settings |
| FR20 | "Did my text arrive?" | The system shall record SMS delivery reports and show a failed "come now" text on the board, so staff hold the place. | Must, part of the "come now" SMS | API `smsDeliveryReport`, ARRIVE, WORDS | Staff board, SMS |
| FR21 | "Yesterday's tickets must not block today." | The system shall close every ticket still open at midnight (Africa/Accra) and log the reason `end_of_day`. | Must | MIDNIGHT | Background |
| FR22 | "The queue must keep running when the internet goes." | The system shall keep the staff board working through an outage from a local copy, save each tap, and replay the taps in order when the connection returns. A call made offline replays as a call on that same ticket. | Must | SCOPE (offline board, 29 Nov), F11, B7, OFFLINE `callTicket`, `occurredAt` | Staff board (PWA) |
| FR23 | "Walk-ins still arrive during an outage." | The system shall let the front-desk board issue desk tickets offline, with codes 901 to 999, and accept them once on replay. | Must | SCOPE (merging tickets after an outage), OFFLINE `createTicket` | Staff board (PWA) |
| FR24 | "Don't text people from a queue you know is stale." | The system shall hold new "come now" texts while the front-desk board is quiet or still replaying, and resume them when it reports nothing pending. | Must, part of the offline board | OFFLINE (`pending`, `texts_held`) | SMS, background |
| FR25 | "Tell me what didn't go through." | The system shall show staff every replayed tap the server refused, with the ticket as it is now. | Must, part of the offline board | OFFLINE (`ticket-conflict` problem) | Staff board |
| FR26 | "Is the doctor in today, before I travel?" | The system shall let staff set today's service status (prescriber in or away, with a note) in one step, and show it in the USSD menu, in SMS and on the board. | Should | SCOPE, F1, API `setServiceStatus` | Staff board, USSD, SMS |
| FR27 | "Use the best predictor we have." | The system shall serve the learned (gradient-boosting) predictor live behind the same predictor port, if it beats M/M/c. | Should | SCOPE, PORT | API (background) |
| FR28 | "Learn how long I take to get here." | The system shall learn each patient's or area's travel lead time from the gap between SMS and check-in (EWMA). | Could | SCOPE, PROP §3 | Background |
| FR29 | "Give me three numbers, not a report." | The system shall show the administrator the day's average wait, patients seen per hour, and staff on duty against demand. | Could | SCOPE (admin report), F15, C2–C3 | Staff board: admin view |
| FR30 | "Log me in as what I am." | The system shall let staff log in with a role account (for example nurse, records, administrator), seed one account per role for the demo, store only password hashes, and let each role do only its own actions. | Must, part of board v1 (SEC06) | LOGIN, PROP §7 | Staff board: login |
| FR31 | "If my time changes, tell me, so I don't waste the morning." | The system shall send an update text with the new time range whenever a waiting patient's expected start time moves by 15 minutes or more, earlier or later, from the time in the last message they got. It sends none after the "come now" text, none while texts are held (FR24), and uses the same outbox and worker as FR09. | Should | UPDATE, PROP §4 step 4, LIZA | SMS |

## Non-functional (NFR): how well must it work?

Every target is a number we can test. The targets marked *proposed* are this draft's suggestion, not a team decision.

| ID | User need | Requirement | Priority | Source | Screen, channel or WCAG |
|---|---|---|---|---|---|
| NFR01 | "Don't let my USSD session time out." (performance) | The system shall answer each USSD step within 10 s, the provider's limit. The 95th-percentile target is to be measured (TBD); 2 s is not a committed target. | Must | API `ussdCallback`, HOST, c4.md (10 s limit); 95th percentile TBD (JOSEPH) | USSD |
| NFR02 | "The board must not make me wait." (performance) | The system shall answer staff reads and writes within 500 ms at the 95th percentile at demo load (one clinic, about 53 joins an hour). | Should | F5, PROP §7 (Obuasi load); 500 ms *proposed* | Staff board |
| NFR03 | (performance) | The predictor shall answer within 50 ms at the 95th percentile over 1,000 snapshots, in process, and fall back to the naive rule on any error. | Must | PORT | API (background) |
| NFR04 | "Text me as soon as it's my time." (performance) | The system shall hand a due "come now" SMS to the provider within 10 s of it being queued, at the 95th percentile, while the provider is up. | Should | OUTBOX (polls every 1–2 s); 10 s *proposed* | SMS |
| NFR05 | "Show me changes other staff make." (performance) | The board shall show another device's change within 15 s, and the web ticket page within 30 s. | Should | API (`getWebTicket` polls ≤ 30 s), frontend `useQueue` (15 s) | Staff board, web ticket page |
| NFR06 | "Staff can issue tickets and call the next patient whatever happens." (availability) | The staff board path (issue a desk ticket, call next) shall be available at least 99.8% of clinic hours in a month, with the cloud path and the offline board in parallel. | Must | SCOPE, F11, PROP §6 (0.9989 computed from assumed figures) | Staff board |
| NFR07 | "I can join from home." (availability) | The cloud path (USSD, web join, SMS sending) shall be available at least 96% of clinic hours in a month, measured by `getHealth`. During a cloud outage only the offline board keeps working, and NFR06 covers it. | Must | PROP §6 (0.964 series), HOST, API `getHealth` | USSD, web, SMS |
| NFR08 | "Don't give me two tickets because the network retried." (reliability) | A request repeated with the same `Idempotency-Key`, or a repeated USSD step, shall never create a second ticket or a second move: 0 duplicates in the retry tests. | Must | API "Safe to repeat", OUTBOX, WEBPHONE | All channels |
| NFR09 | "Don't lose my text." (reliability) | The system shall deliver each "come now" SMS at least once: 0 lost messages in the fault-injection test (provider down, network down). Duplicates are counted and reported, not promised away. | Should | SCOPE (fault-injection test), OUTBOX | SMS |
| NFR10 | "What I did offline must count." (reliability) | Every tap made offline shall be applied or shown to staff as a refused replay: 0 taps lost without a trace after a replay. | Must | SCOPE (offline board), OFFLINE | Staff board (PWA) |
| NFR11 | "Know when the system is down." (reliability) | The health check shall tell "up" from "database down" (200 against 503), so availability can be measured. | Must | API `getHealth`, plan #12 | Monitoring |
| NFR12 | "Is the prediction any good?" (predictor) | The learned model shall be evaluated offline against the naive and M/M/c baselines on held-out synthetic days, reporting MAE in minutes and the share within ±15 minutes. | Must | SCOPE, PROP §3 | Paper (#13) |
| NFR13 | (predictor) | The learned model shall replace the default predictor only if its held-out MAE is lower than M/M/c's. | Should | SCOPE, PORT | API (background) |
| NFR14 | "Don't promise a time you can't keep." (predictor) | At least 75% of real waits on held-out synthetic days shall fall inside the range shown to the patient. | Should | PROP §5, PORT; 75% *proposed* (naive range reached 92% in PR #72) | USSD, web, SMS |
| NFR15 | "Fewer wasted hours, fewer missed turns." (predictor) | The evaluation shall compare fixed, mean-based and uncertainty-aware "come now" timing with each predictor, reporting minutes waiting at the clinic, missed turns and doctor idle time. | Should | RQ (proposed) | Paper (#13) |
| NFR16 | "Easy enough to use on a busy morning." (usability) | The staff board and the patient web page shall each score a mean SUS of at least 68 in the usability tests. | Should | Plan #30, [SUS note](../../knowledge/system-usability-scale.md) | Staff board, web |
| NFR17 | "Don't keep my number longer than you need." (privacy) | The system shall delete or null the phone number on every ticket 30 days after the ticket's service day. Ticket and event history is kept without phone numbers, for records and statistics, behind staff access control. | Should | RETAIN (Act 843 s.24), PROP §7 (30 days) | Database |
| NFR18 | "Don't show my number to anyone." (privacy) | No API response, event or log shall hold a full phone number or the gateway secret: 0 found in an automated scan of responses and logs. | Must | API conventions, `ussdCallback` | All channels |
| NFR19 | "Stop people faking tickets." (security) | The web join shall answer 429 with `Retry-After` once a client IP, a phone number or the clinic's daily web cap is over its limit, and USSD and desk tickets shall keep working. | Must | WEBPHONE, API `joinFromWeb` | Web: join page |

## Accessibility (ACC): what enables equitable access? (WCAG 2.2 AA)

| ID | User need | Requirement | Priority | Source | Screen, channel or WCAG |
|---|---|---|---|---|---|
| ACC01 | "I have a basic button phone." | The system shall let a patient join, check and cancel with USSD and receive texts by SMS, with no smartphone or data. | Must | SCOPE, PROP §5 | USSD, SMS (outside WCAG) |
| ACC02 | "I don't own a phone at all." | The system shall give a patient with no phone the same place in the same queue, through a desk ticket. | Must | PROP §9, SCOPE | Staff board |
| ACC03 | "I can't tell red from green." | The board shall show every status and warning in words ("Arrived", "Late", "Text failed"), never by colour alone. | Must | WORDS, PROP §5 | Staff board; 1.4.1 |
| ACC04 | "I don't use a mouse." | Every board and web page action shall work with the keyboard alone, with a visible focus that is never hidden behind other content. | Must | PROP §5 | Staff board, web; 2.1.1, 2.4.7, 2.4.11 |
| ACC05 | "My screen reader must know what each control does." | Every control shall have a name, role and state; form fields shall have visible labels. | Must | PROP §5, [Visual Access ACC01](../../knowledge/visual-access-accessibility-requirements.md) | Staff board, web; 4.1.2, 3.3.2 |
| ACC06 | "Tell me what went wrong and how to fix it." | Errors shall say what failed and what to do next, and move focus to the first problem. | Must | Visual Access ACC06 | Web join page, staff board; 3.3.1, 3.3.3 |
| ACC07 | "Tell me when my ticket changes without me looking." | The web ticket page shall announce a change to the ticket (not each refresh) to screen readers. | Must | Visual Access ACC06 | Web ticket page; 4.1.3 |
| ACC08 | "I can't read small or faint text." | Text shall have 4.5:1 contrast (3:1 for controls), and pages shall work at 200% zoom and 320 px wide with no sideways scrolling. | Must | Visual Access ACC04 | Staff board, web; 1.4.3, 1.4.11, 1.4.4, 1.4.10 |
| ACC09 | "My hands shake; the buttons are small." | Targets shall be at least 24 × 24 CSS px, and the board's main actions larger. | Should | Visual Access ACC07 | Staff board, web; 2.5.8 |
| ACC10 | "In a dialog I get lost." | The move-up and confirm dialogs shall keep focus inside, close with Escape, and return focus to the button that opened them. | Must | PROP §5 | Staff board; 2.4.3, 2.1.2 |
| ACC11 | "I closed the page; how do I get my ticket back?" | The join page shall remember the ticket on that phone and offer "Open my ticket" until the visit is over. | Won't (this term) | A11Y (proposal 2b) | Web join page |
| ACC12 | "The text is too small and I don't know how to zoom." | The patient pages shall have A− and A+ buttons that change the text size, remember the choice, and still fit 320 px wide. | Won't (this term) | A11Y (proposal 3) | Web; 1.4.4 |
| ACC13 | "I can't hear my number being called." | A patient without the web page shall learn it is their turn without hearing, by a text or a screen at the desk (to be chosen). | Won't (this term) | A11Y (proposal 4) | SMS or desk screen |

## Usability (USE): what makes interaction easy and effective?

| ID | User need | Requirement | Priority | Source | Screen, channel or WCAG |
|---|---|---|---|---|---|
| USE01 | "I do every job; I have no time for data entry." | Each staff action (check in, call next, done, missed, recall) shall take 2 taps or fewer and add no new data entry. | Must | F5 | Staff board |
| USE02 | "Use the words we use." | The board shall show the statuses as Booked, Arrived, At desk, Done and Missed. | Must | WORDS | Staff board |
| USE03 | "Quick to dial, quick to finish." | Joining by USSD shall take at most three screens: (service status), travel band, ticket. With English only, the contract's language screen asks nothing useful; dropping it is the backend owner's call (ENGLISH). | Must | API `ussdCallback` menu, ENGLISH, LIZA | USSD |
| USE04 | "Time and place first." | Every message shall put the time range and position first, as clock times ("10:30-11:00"), never a single time. | Must | PROP §5 | USSD, SMS, web ticket page |
| USE05 | "Just tell me when to leave home." | The web ticket page, the USSD ticket screen and the USSD "Check my ticket" screen shall say when to leave home (start of the range minus the top of the travel band), and the web page shall say "leave now" once the text has gone out. | Must | F10, SCOPE (travel band), PARITY | Web ticket page, USSD |
| USE06 | "Ask me before I lose a patient." | Marking a patient missed shall ask for confirmation first, and "Keep" shall change nothing. | Should | ARRIVE (no-show is a staff decision) | Staff board |
| USE07 | "Don't make me type my number twice." | No page shall ask for the same information twice in one visit. | Should | WCAG 2.2 | Web join page; 3.3.7 |

## Security and privacy (SEC): how is user information protected?

| ID | User need | Requirement | Priority | Source | Screen, channel or WCAG |
|---|---|---|---|---|---|
| SEC01 | "Don't ask me about my illness." | The system shall store only phone number, travel band, language, ticket, clinic and timestamps: no name, symptom or diagnosis. | Must | PROP §7, §9 (Act 843) | All channels |
| SEC02 | "My number is private." | The system shall never return a full phone number; responses carry the masked form (`+233 24*****11`). | Must | API conventions | Staff board, web |
| SEC03 | "My priority reason is nobody's business." | Priority reasons shall appear only on staff endpoints and in the event log, never on the web page, USSD or SMS. | Must | PRIORITY | Staff board only |
| SEC04 | "Nobody should find my ticket by typing my number." | When a web join finds an active ticket for the number, the reply shall say nothing about it; the patient finds it by USSD. | Must | WEBPHONE | Web join page |
| SEC05 | "Only I should see my web ticket." | The web ticket page shall be reached only by a random ticket id, show only public fields, answer 404 for USSD and desk tickets, and answer 404 from midnight after the ticket's day. | Must | WEBPHONE, API `getWebTicket` | Web ticket page |
| SEC06 | "Only staff can change the queue." | Staff endpoints shall need a role-scoped token from a staff login (FR30). A role shall get 403 for an action it may not do, and another clinic's tickets shall answer 404. | Must | API `staffToken`, LOGIN | Staff board |
| SEC07 | "Every move is traceable to a person." | Every staff move shall record the staff user (`actorId`), and the event log shall be append-only. | Must | SCOPE (override logged), F12, API | Staff board, event log |
| SEC08 | "Nobody fakes the phone company's calls." | The USSD and SMS callbacks shall check the shared path secret in constant time, answer 403 when it is wrong, and log only the route template. | Must | API `ussdCallback`, `smsDeliveryReport` | Gateway |
| SEC09 | "Don't text strangers on our bill." | The web join shall accept Ghana mobile numbers only (`+233` and nine digits). | Must | WEBPHONE | Web join page |
| SEC10 | (security) | All traffic between browsers, the gateway and the API shall use HTTPS; the database shall not be reachable from the internet. | Must | HOST, c4.md | All channels |
| SEC11 | (security) | The backend shall load only the team's own model file, never one from an upload or a URL. | Should, with FR27 | PORT | API (background) |
| SEC12 | "Tell me why you want my number." | The web join page shall say, before the patient sends, what the number is used for and when it is removed (a purpose notice). The first text each patient receives shall say it in one short sentence, so USSD and desk patients get it too, without an extra USSD screen. | Must | PROP §9 (Act 843), NOTICE | Web join page, SMS |

## User-specific (UST): what particularly serves our users?

| ID | User need | Requirement | Priority | Source | Screen, channel or WCAG |
|---|---|---|---|---|---|
| UST01 | "Getting a car can take an hour, even though I live close." | The patient shall choose a travel band (under 15 min, 15–30, 30–60, over 1 h) when joining, and the "come now" timing and hold window shall use it. | Must | SCOPE, F2, F10, A3, A8 | USSD, web join page, desk |
| UST02 | "Write my code on a chit." | Every desk ticket shall have a short code (`B-047`) staff can write or print on a paper chit. | Must | F13, B9 | Staff board |
| UST03 | "Emergencies can't wait for bookings." | Walk-in and emergency patients shall never be blocked or pushed back by phone tickets: staff can always issue a desk ticket and move an emergency first. | Must | F4 | Staff board |
| UST04 | "Our computers are desktops." | The staff board shall be designed and tested for a desktop browser first, then a phone. | Must | F14, B8 | Staff board |
| UST05 | (retired 3 Dec) | Twi messages are Won't for now (CON11). English only; Twi is a possible future feature if a need appears. | Won't | ENGLISH, A14 (all survey patients chose English) | USSD, SMS |
| UST06 | "Messages should sound like my clinic, not a machine." | Every SMS shall name the facility and use a personal tone. | Should | F8 | SMS |
| UST07 | "A late text shouldn't cost me my turn." | The hold window shall count from when the SMS was sent, not when it was queued, and the board shall show "Text failed" so staff hold the place. | Must | ARRIVE, WORDS | Staff board, SMS |

## Constraints (CON): limits, not features

| ID | Constraint | Source |
|---|---|---|
| CON01 | One clinic, one queue. More than one clinic is a Won't. | SCOPE |
| CON02 | USSD and SMS run in the Africa's Talking sandbox only; no real handsets. | SCOPE, PROP §7 |
| CON03 | No real patient data and no live pilot. Data comes from the synthetic generator (a Must), validated against published figures, with weekday and month effects. | SCOPE, F6, PROP §7 |
| CON04 | No diagnosis or triage AI. Priority is always a staff decision. | SCOPE, PROP §9 |
| CON05 | Working demo by 10 Dec; Shoulds and measurement 11–14 Dec; ASERC 18 Dec. | SCOPE |
| CON06 | The API contract is frozen at v0.2. A change needs a `decisions/` file and a version bump. | [Freeze decision](../../decisions/2026-11-24-freeze-the-api-contract-at-v0-2.md) |
| CON07 | Stack and hosting: synchronous FastAPI and PostgreSQL 16, a separate outbox worker process, a React and TypeScript board, one always-on free VM. | [Stack](../../decisions/2026-11-24-backend-stack-sync-fastapi-and-postgres.md), OUTBOX, HOST |
| CON08 | A USSD reply is at most 160 characters and must arrive within 10 s. | API `ussdCallback`, c4.md |
| CON09 | Staff log in with a role-based account. The demo seeds one account per role (for example nurse, records, administrator), not pre-made tokens. The API shape is the backend owner's choice (#8). | LOGIN |
| CON10 | A clinic issues at most 999 ticket codes a day (900 from the cloud and 901–999 offline, from v0.2.1). | API, OFFLINE |
| CON11 | Won't: WhatsApp, patient accounts, joining by SMS, lab and pharmacy stages, EMR or NHIS integration, payments, Twi messages (a possible future feature). | SCOPE, API (no SMS join route), ENGLISH |
| CON12 | Health data is "special personal data" under Ghana's Data Protection Act, 2012 (Act 843). A real deployment needs the hospital registered with the Data Protection Commission. | PROP §9 |
| CON13 | SMS is outbound only: the system sends notifications, and patients cannot join, check, cancel or reply by SMS. Patients use USSD, the web page or the desk instead. | JOSEPH, SCOPE, API (no inbound SMS route) |
| CON14 | Accessibility: no participant had a visual impairment, so no story rests on one. The general WCAG 2.2 AA features (ACC03–ACC10: labels, contrast, text size, screen-reader-friendly markup) stay, because such users exist whether or not we met them. | JOSEPH, PROP §5 |
| CON15 | No hashed phone numbers. Numbers are removed 30 days after the service day (NFR17), and the statistics use ticket history with no numbers, so the proposal's hashing (§7) is dropped. The paper says why. | NOHASH, RETAIN, PROP §7 |

## Counts

| Class | Must | Should | Could | Total |
|---|---|---|---|---|
| FR | 26 | 3 | 2 | 31 |
| NFR | 10 | 9 | 0 | 19 |
| ACC | 9 | 1 | 0 | 10 |
| USE | 5 | 2 | 0 | 7 |
| SEC | 11 | 1 | 0 | 12 |
| UST | 5 | 1 | 0 | 6 |
| **All** | **66** | **17** | **2** | **85** |

Plus 15 constraints (CON01–CON15). UST05 (Twi) and ACC11–ACC13 (after ASERC) are Won't and not counted.

## Open questions for Liza

See [traceability](traceability.md#open-questions). Joseph answered several on 3 Dec and Liza settled the rest the same day, except the daily ticket ceiling and the start-of-day service time, which are not requirements decisions.
