# Twɛn scenarios

**Owner:** Liza Aikins (#5). **Used by:** the diagrams (#7), the test plan (#11) and the paper (#13).

A **scenario** is a group of requirements that makes sense on its own and delivers one service ([scenarios group requirements](../../knowledge/scenarios-group-requirements.md)). Each scenario below is one piece of a clinic day. It names the [user stories](user-stories.md) it covers and the [requirements](requirements-matrix.md) it holds, and suggests a diagram for it. The diagrams are Eric's call (#7); the suggestions are a starting point.

Every requirement has exactly one home scenario, so the list adds up to the matrix's 85. UST05 (Twi) is Won't and has none. Constraints (CON) apply to every scenario.

## Summary

| ID | Scenario | Who | Stories | Priority | Suggested diagram |
|---|---|---|---|---|---|
| S1 | Join the queue from home | Patient | US01, US03, US05 | Must | Sequence: USSD join and web join |
| S2 | Wait at home and come when texted | Patient | US02, US04, US12, US15 | Must (update texts Should) | Sequence: outbox worker sends the "come now" text |
| S3 | A morning at the desk | Records staff, nurse | US06, US07, US11, US16 | Must | Activity: check in, call next, mark done |
| S4 | A patient who isn't there | Nurse | US08 | Must | State: ticket statuses (Booked to Done or Missed) |
| S5 | An emergency or priority patient | Nurse | US09 | Must | Activity: move-up with a fixed reason |
| S6 | The internet goes down | Records staff | US10 | Must | Sequence: offline taps and replay |
| S7 | The prescriber is away today | Nurse, patient | US13 | Should | none needed (one switch) |
| S8 | End of the day | Administrator, system | US14 | Must (admin numbers Could) | none needed |
| S9 | Predicting the wait | System | US01, US04 (indirectly) | Must (learned model live Should) | Component: the predictor port and its three adapters |

The whole set fits one **use case diagram**: patient, nurse, records staff, administrator, and the SMS and USSD provider as an external actor ([external services as actors](../../knowledge/external-services-as-use-case-actors.md)).

## S1. Join the queue from home

A patient dials the USSD code or opens the web page, picks a travel band, and gets a code, a place in line, a time range and when to leave home. No login, no health questions.

**Requirements:** FR01, FR03, FR04, FR06, FR07, UST01, USE03, USE07, SEC01, SEC04, SEC05, SEC09, SEC12, NFR01, NFR08, NFR19, ACC01, ACC06, ACC07

## S2. Wait at home and come when texted

The patient checks their ticket, gets update texts if the time moves by 15 minutes or more, and gets one "come now" text in time to travel. Their place is held until the hold window ends.

**Requirements:** FR02, FR09, FR10, FR20, FR31, USE04, USE05, UST06, UST07, NFR04, NFR05, NFR09

## S3. A morning at the desk

Staff log in, issue desk tickets for walk-ins (with or without a phone), check patients in, call the next patient who is here, and mark them done. Every action is two taps or fewer and logged.

**Requirements:** FR05, FR11, FR12, FR13, FR17, FR18, FR19, FR30, USE01, USE02, UST02, UST04, ACC02, ACC03, ACC04, ACC05, ACC08, ACC09, SEC02, SEC06, SEC07, SEC08, SEC10, NFR02, NFR16, NFR18

## S4. A patient who isn't there

A called patient has stepped out, or a texted patient is late. The nurse decides: recall them behind everyone present, or mark them missed after a confirmation. The system never marks a no-show by itself.

**Requirements:** FR14, FR15, USE06

## S5. An emergency or priority patient

A nurse moves a patient ahead with a reason from the fixed list. The log records who, why and from where to where. The reason never reaches the patient's screens or texts.

**Requirements:** FR16, UST03, SEC03, ACC10

## S6. The internet goes down

The front-desk board keeps working from a local copy, issues walk-in tickets 901 to 999, and replays the taps in order when the connection returns. New texts wait until the replay finishes, and refused taps are shown to staff.

**Requirements:** FR22, FR23, FR24, FR25, NFR06, NFR10

## S7. The prescriber is away today

A nurse sets "prescriber away" in one step, and patients see it in the USSD menu and in their texts before they travel.

**Requirements:** FR26

## S8. End of the day

At midnight every open ticket closes. Phone numbers are removed 30 days after the service day. The administrator sees three numbers about the day, and the health check shows whether the system was up.

**Requirements:** FR21, FR29, NFR07, NFR11, NFR17

## S9. Predicting the wait

Behind every time range: the naive and M/M/c predictors serve the demo, the learned model is evaluated offline against them, and it goes live only if it beats M/M/c.

**Requirements:** FR08, FR27, FR28, NFR03, NFR12, NFR13, NFR14, NFR15, SEC11

## Sprints

The [scope cut](../../decisions/2026-11-23-cut-scope-to-fit-milestone-2.md) puts the Musts of S1 to S6, S8 and S9 in Sprint 3 (working demo by 10 Dec). FR31 (update texts, S2), S7 and the learned model going live (S9) follow on 11–14 Dec, then measurement.
