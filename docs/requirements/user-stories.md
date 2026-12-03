# Twɛn user stories

**Status:** drafted by Joseph Etse; reviewed and extended by Liza Aikins on 3 Dec. Liza agreed with most of the draft, changed it where she disagreed, and added FR31, US15, US16, CON15 and the scenarios (see [what was resolved](traceability.md#resolved-on-3-dec-by-liza)).

Sixteen stories, one per need. Each has a MoSCoW priority, the requirement IDs it covers ([matrix](requirements-matrix.md)), and acceptance criteria as Given / When / Then. Each criterion is short and can be ticked off ([acceptance criteria](../../knowledge/acceptance-criteria-specific-and-simple.md)). People are named by user role; the personas are #6's work.

| ID | User role | Story | Priority |
|---|---|---|---|
| US01 | Patient, USSD | Join the queue from any phone | Must |
| US02 | Patient, USSD | Check or cancel my ticket | Must |
| US03 | Patient, web | Join from a smartphone and follow my ticket | Must |
| US04 | Patient, SMS | Get a "come now" text in time to travel | Must |
| US05 | Patient with a button phone and low literacy | Understand every screen and text | Must |
| US06 | Patient with no phone | Get the same place at the desk | Must |
| US07 | Nurse | Check in and call the next patient who is here | Must |
| US08 | Nurse | Hold, recall or mark missed a patient who isn't there | Must |
| US09 | Nurse | Move an emergency or priority patient ahead, by fixed rules | Must |
| US10 | Records staff | Keep the queue running offline | Must |
| US11 | Staff member, any ability | Run the board without a mouse or colour | Must |
| US12 | Patient, SMS | Get texts that name my clinic | Should |
| US13 | Nurse | Tell patients the prescriber is away today | Should |
| US14 | Administrator | See three numbers about today | Could |
| US15 | Patient, SMS | Get a text if my expected time changes | Should |
| US16 | Any staff member | Log in as my role and do only my role's actions | Must |

---

## US01. Join the queue from any phone (Must)

**As a** patient, **I want** to get a ticket by dialling a USSD code, **so that** I can keep working instead of queuing at dawn.

**Requirements:** FR01, FR06, FR07, FR08, UST01, USE03, NFR01, ACC01

- **Given** I dial the clinic's code, **when** I pick "Join the queue" and "30-60 min", **then** the session ends with my code, my position, a time range such as "10:30-11:00" and when to leave home, in 160 characters or fewer.
- **Given** I already have an active ticket, **when** I dial again, **then** I see that ticket and no second one is made.
- **Given** the network repeats my last step, **when** the step arrives twice, **then** only one ticket exists.
- **Given** any step, **when** the reply is measured, **then** it never arrives after 10 s. The 95th-percentile target is to be measured (TBD).
- **Given** a desk ticket and a web ticket were issued before mine, **when** I look at my position, **then** I am behind both.

## US02. Check or cancel my ticket (Must)

**As a** patient, **I want** to check my place or cancel by USSD, **so that** I know when to plan to leave, and free my place if I can't come.

**Requirements:** FR02, FR06, SEC04, USE05

- **Given** I have an active ticket from any channel, **when** I choose "Check my ticket", **then** I see the code, position, time range and when to leave home.
- **Given** I chose "Check my ticket", **when** I press 1 (Cancel), **then** my ticket is cancelled and the event log records it.
- **Given** I have no active ticket, **when** I choose "Check my ticket", **then** I am told I have none and offered "Join".

## US03. Join from a smartphone and follow my ticket (Must)

**As a** patient or a companion with a smartphone, **I want** to join on a web page and see my ticket, **so that** I don't have to dial or stand in line.

**Requirements:** FR03, FR04, FR06, FR07, USE05, SEC04, SEC05, SEC09, SEC12, NFR05, NFR08, NFR19

- **Given** the join page, **when** I open it, **then** it says what my number is used for and when it is removed, before I send anything.
- **Given** the join page, **when** I enter a Ghana mobile number and a travel band and send, **then** I get a ticket code and a private link to my ticket page.
- **Given** my answer was lost on a weak network, **when** the page retries with the same key, **then** I get the same ticket, not an error.
- **Given** the number already has an active ticket, **when** I send, **then** I am told to check by USSD, and nothing about that ticket is shown.
- **Given** a number that is not `+233` and nine digits, **when** I send, **then** the page explains the format and sends nothing.
- **Given** my ticket page is open, **when** staff change my ticket, **then** the page shows it within 30 s.
- **Given** it is past midnight after my ticket's day, **when** I open the link, **then** the page says the ticket is not found.

## US04. Get a "come now" text in time to travel (Must)

**As a** patient waiting at home or at work, **I want** a text telling me when to leave, **so that** I arrive just before my turn and don't lose it on a slow trotro.

**Requirements:** FR09, FR10, FR20, UST01, UST07, USE04, NFR04, NFR09, NFR14, SEC12

- **Given** this is the first text I get about my ticket, **when** I read it, **then** one short sentence says what my number is used for.
- **Given** I chose "30-60 min", **when** my predicted wait falls to 60 minutes plus the buffer, **then** one "come now" text is queued for me.
- **Given** the text was queued, **when** the provider is up, **then** it is handed over within 10 s.
- **Given** the provider was down for 20 minutes, **when** the text finally goes, **then** my hold window counts from the send time, not the queue time.
- **Given** my hold window has passed, **when** staff look at the board, **then** my ticket shows "Late", and I stay in the queue until a nurse decides.
- **Given** the text failed, **when** staff look at the board, **then** my ticket shows "Text failed".
- **Given** the fault-injection test (provider down, network down), **when** it ends, **then** no text was lost, and any duplicates are counted.

## US05. Understand every screen and text (Must)

**As a** patient with a button phone who finds reading hard, **I want** short, plain screens with the numbers first, **so that** I can join and act on the text without help.

**Requirements:** ACC01, USE03, USE04, CON08

- **Given** any USSD screen or SMS, **when** it is counted, **then** it is 160 characters or fewer, including the `CON ` or `END ` prefix.
- **Given** any message about my ticket, **when** I read it, **then** the time range and my position come before any other words.
- **Given** a button phone with no data, **when** I join, check and cancel, **then** every step works by USSD and SMS alone.
- **Given** the usability tests (#30), **when** one participant uses the USSD simulator on a button phone, **then** they join without help.

## US06. Get the same place at the desk (Must)

**As a** patient with no phone, **I want** a ticket from the desk, **so that** I get a fair place even though I can't dial.

**Requirements:** FR05, FR07, ACC02, UST02, UST03

- **Given** I have no phone, **when** the records staff issue a desk ticket, **then** I get a code such as `B-047` that they can write on a chit.
- **Given** my desk ticket, **when** I look at the queue order, **then** I am placed by issue time, like phone tickets.
- **Given** I want to go home and come back, **when** staff issue the ticket with my phone and a travel band and "wait off site", **then** I get a "come now" text like a USSD patient.
- **Given** an emergency walks in, **when** staff issue a desk ticket and move it first, **then** no phone ticket blocks it.

## US07. Check in and call the next patient who is here (Must)

**As a** nurse covering every job, **I want** one tap to check a patient in and one to call the next, **so that** I never call someone still travelling and add no paperwork.

**Requirements:** FR11, FR12, FR13, FR18, USE01, USE02, NFR02, NFR05

- **Given** a booked patient arrives, **when** I tap "Check in", **then** they show as "Arrived" and keep their place.
- **Given** the first ticket is still travelling and the second has arrived, **when** I tap "Call next", **then** the second is called.
- **Given** nobody has arrived, **when** I tap "Call next", **then** the board says so and nobody is called.
- **Given** my tap's answer was lost, **when** the board retries with the same key, **then** only one patient is called.
- **Given** a patient at the desk, **when** I tap "Mark done", **then** they show as "Done" and leave the line.
- **Given** any of these actions, **when** counted, **then** it takes 2 taps or fewer and asks me to type nothing.

## US08. Hold, recall or mark missed a patient who isn't there (Must)

**As a** nurse, **I want** to decide what happens to a patient who doesn't answer, **so that** nobody loses their place to a late text or a short step outside.

**Requirements:** FR10, FR14, FR15, USE06, UST07

- **Given** I called a patient who stepped out, **when** I tap "Recall", **then** they go behind everyone who is here now, and the log records it.
- **Given** a recalled patient, **when** everyone present has been called, **then** "Call next" calls them again.
- **Given** a late patient, **when** I tap "Mark missed", **then** the board asks first, and "Keep" changes nothing.
- **Given** no staff action, **when** a hold window passes, **then** the ticket is never closed automatically.

## US09. Move an emergency or priority patient ahead, by fixed rules (Must)

**As a** nurse, **I want** to move a patient ahead with a reason from the clinic's list, **so that** emergencies go first and everyone can see the rules are the same for all.

**Requirements:** FR16, FR18, SEC03, SEC07, UST03

- **Given** the move-up dialog, **when** I open it, **then** it offers only pregnant, older person, disability, emergency and correction.
- **Given** I pick "correction", **when** I leave the note empty, **then** the move is refused with a message.
- **Given** I move a patient to place 1 for "emergency", **when** the move succeeds, **then** everyone else shifts down one, and the log records me, the reason and the old and new places.
- **Given** a patient was moved for "pregnant", **when** they check USSD, the web page or an SMS, **then** no reason is shown.

## US10. Keep the queue running offline (Must)

**As** records staff at the front desk, **I want** the board to keep working when the internet or power fails, **so that** the clinic doesn't stop during the weekly outage.

**Requirements:** FR22, FR23, FR24, FR25, NFR06, NFR10

- **Given** the board was open, **when** the connection drops, **then** I can still check in, call, mark done or missed, and issue walk-in tickets.
- **Given** I issue a walk-in offline, **when** the ticket appears, **then** its code is between 901 and 999.
- **Given** the connection returns, **when** the board replays my taps, **then** each tap is applied once, in order, with the time I tapped.
- **Given** a replayed tap the server refuses, **when** replay ends, **then** the board lists it with the ticket as it is now.
- **Given** the board is replaying, **when** a patient's turn nears, **then** no new "come now" text goes out until nothing is pending.
- **Given** a month of clinic hours, **when** availability is measured (#12), **then** staff could issue tickets and call next at least 99.8% of the time.

## US11. Run the board without a mouse or colour (Must)

**As a** member of staff, including anyone who uses the keyboard, a screen reader or large text, **I want** every board action reachable by keyboard and every status in words, **so that** anyone on duty can run the queue.

No participant had a visual impairment, so this story rests on WCAG 2.2 AA and our accessibility goal, not on research.

**Requirements:** ACC03, ACC04, ACC05, ACC06, ACC08, ACC09, ACC10, UST04

- **Given** the board in a desktop browser, **when** I use only Tab, Enter and Escape, **then** I can filter, check in, call next, recall, move up and mark missed.
- **Given** any ticket, **when** a screen reader reads it, **then** it says the code, status word and any warning ("Late", "Text failed").
- **Given** the move-up dialog, **when** I press Tab, **then** focus stays inside, and Escape returns it to the button that opened it.
- **Given** an action is refused, **when** the error shows, **then** it says why, and a screen reader announces it.
- **Given** 200% zoom, **when** I use the board, **then** nothing is cut off and text keeps 4.5:1 contrast.

## US12. Get texts that name my clinic (Should)

**As a** patient, **I want** every text to name my clinic in a personal tone, **so that** I trust it and know who sent it.

**Requirements:** UST06

Messages are in English only. Twi (UST05) is a possible future feature, not part of this release.

- **Given** any SMS, **when** I read it, **then** it names the clinic.
- **Given** any SMS, **when** I reply to it, **then** nothing in the queue changes: SMS is outbound only (CON13).

## US13. Tell patients the prescriber is away today (Should)

**As a** nurse, **I want** to set "prescriber away" in one step, **so that** patients don't make a wasted trip.

**Requirements:** FR26, USE01

- **Given** the board, **when** I switch "Prescriber in" off and add a note, **then** it takes one step and the log records it.
- **Given** the prescriber is away, **when** a patient dials USSD, **then** the menu shows it before "Join".
- **Given** the prescriber is away, **when** a "come now" text goes out, **then** it carries the status.

## US14. See three numbers about today (Could)

**As an** administrator, **I want** to see today's average wait, patients seen per hour, and staff on duty against demand, **so that** I can plan staffing without a paper register.

**Requirements:** FR29, FR19, FR18

- **Given** the admin view, **when** I open it, **then** I see exactly those three numbers for today.
- **Given** staff change the number on duty, **when** I refresh, **then** "staff on duty against demand" changes.
- **Given** the numbers, **when** compared with the event log, **then** each is computed from it and matches.

## US15. Get a text if my expected time changes (Should)

**As a** patient waiting at home or at work, **I want** a text when my expected time moves a lot, **so that** I can plan my morning around the new time instead of finding out at the clinic.

**Requirements:** FR31, FR19, FR24, USE04, UST06, SEC03

- **Given** my last message said "10:30-11:00", **when** fewer staff come on duty and my expected start moves to 10:45 or later, **then** I get one text with the new range.
- **Given** my expected start moves earlier by 15 minutes or more (for example, people ahead cancelled), **when** the time is recomputed, **then** I get one text with the new range.
- **Given** my expected start moves by less than 15 minutes, **when** the time is recomputed, **then** no text is sent.
- **Given** my time moves twice by 15 minutes or more, **when** each move happens, **then** I get a text each time, and each counts from the time in my last message.
- **Given** my "come now" text has gone, **when** my time changes, **then** no update text is sent.
- **Given** the front-desk board is offline or replaying, **when** my time changes, **then** the update waits until texts resume (FR24).
- **Given** I was moved behind a priority patient, **when** I read the update, **then** it gives no reason for the change.

## US16. Log in as my role and do only my role's actions (Must)

**As a** member of staff (nurse, records staff or administrator), **I want** to log in with my role's account, **so that** the log shows which role did what, and nobody outside the clinic can change the queue.

**Requirements:** FR30, SEC06, SEC07, CON09

- **Given** the board's login page, **when** I enter my role account's name and password, **then** I see the board with only my role's actions.
- **Given** a wrong password, **when** I try to log in, **then** I am told it failed, without saying whether the name or the password was wrong.
- **Given** I am not logged in, **when** anything calls a staff action, **then** it is refused and the queue does not change.
- **Given** I am logged in as records staff, **when** I try an action only a nurse may do, **then** it is refused (403) and the board says why.
- **Given** I check in a patient, **when** the event log is read, **then** it records my staff account as the one who did it.
- **Given** the database, **when** the staff accounts table is read, **then** it holds password hashes only, never a password.
