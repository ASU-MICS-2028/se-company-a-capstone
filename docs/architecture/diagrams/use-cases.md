# Use case diagrams: who uses Twɛn, and for what

**Status:** draft for [#85](https://github.com/ASU-MICS-2028/se-company-a-capstone/issues/85), part of [#7](https://github.com/ASU-MICS-2028/se-company-a-capstone/issues/7). See the [diagram list](README.md) for the other figures and the key to "built" and "designed".

A use case diagram shows who uses a system and what goals they reach with it, not the order of steps ([note](../../../knowledge/use-case-diagram.md)). An **actor** is anything outside the system that takes part: a person, or an outside system such as the SMS gateway ([external services as actors](../../../knowledge/external-services-as-use-case-actors.md)). Each oval is a goal, written in the user's words. There are two figures, one for patients and one for staff, so each stays readable on a slide.

**How to read them.** A rounded box is a use case, inside the Twɛn boundary. Dark blue boxes are people, grey boxes are outside systems or the clock. A plain line means the actor takes part. A dotted arrow marked «include» means the first use case always runs the second; «extend» means the first one adds to the second only under the condition in brackets ([include versus extend](../../../knowledge/include-versus-extend.md)). A dashed border means designed, not built yet. Mermaid has no use case diagram, so these are flowcharts drawn in UML's shapes.

## Figure UC-1: patients and the outside systems

**Figure UC-1:** what a patient can do with Twɛn on a basic phone or a smartphone, and the outside systems that take part. Africa's Talking carries USSD and Nalo carries the texts (PR #110).

**Covers:** FR01, FR02, FR03, FR04, FR06, FR07, FR08, FR09, FR20, FR21, FR24, FR31, ACC01, CON13, SEC12.

```mermaid
flowchart LR
    basic["<b>Patient on a basic phone</b><br/>[actor]<br/>USSD and SMS"]
    smart["<b>Patient or companion<br/>on a smartphone</b><br/>[actor]<br/>web page and SMS"]

    subgraph twen ["Twɛn"]
        join(["UC1. Join the queue"])
        check(["UC2. Check my ticket"])
        cancel(["UC3. Cancel my ticket<br/>(USSD only)"])
        predict(["UC4. Predict the wait"])
        come(["UC5. Get the come-now text"])
        hold(["UC6. Hold new texts"])
        update(["UC7. Get an update text<br/>(Should)"])
        report(["UC8. Record whether<br/>a text arrived"])
        close(["UC9. Close the day<br/>at midnight"])
    end

    at["<b>Africa's Talking</b><br/>[actor: outside system]<br/>USSD gateway, sandbox"]
    nalo["<b>Nalo</b><br/>[actor: outside system]<br/>SMS gateway"]
    model["<b>Predictor</b><br/>[actor: swappable component]<br/>naive, M/M/c, later the learned model"]
    clock["<b>Clock</b><br/>[actor: time]<br/>midnight in Accra"]

    basic --- join
    basic --- check
    basic --- cancel
    basic --- come
    basic --- update
    smart --- join
    smart --- check
    smart --- come
    smart --- update

    join -. "«include»" .-> predict
    check -. "«include»" .-> predict
    come -. "«include»" .-> predict
    update -. "«include»" .-> predict
    cancel -. "«extend»<br/>[picks Cancel on the<br/>check screen]" .-> check
    hold -. "«extend»<br/>[front desk board quiet<br/>or still replaying]" .-> come

    join --- at
    check --- at
    cancel --- at
    come --- nalo
    update --- nalo
    report --- nalo
    predict --- model
    close --- clock

    classDef person fill:#08427b,stroke:#052e56,color:#ffffff
    classDef external fill:#6b6b6b,stroke:#4d4d4d,color:#ffffff
    classDef built fill:#ffffff,stroke:#1168bd,color:#000000
    classDef designed fill:#ffffff,stroke:#1168bd,color:#000000,stroke-dasharray:5 4
    class basic,smart person
    class at,nalo,model,clock external
    class join,check,cancel,predict,come,hold,close built
    class update,report designed
    style twen fill:none,stroke:#1168bd,stroke-width:2px
```

### Key for Figure UC-1

| Use case | What the patient (or system) gets | Built? | Requirements |
|---|---|---|---|
| UC1. Join the queue | A ticket with a code, a place and a time range, by USSD or the web page. One open ticket per phone | Built: web, and USSD (#53). USSD has not yet run through Africa's Talking | FR01, FR03, FR06, FR07, ACC01 |
| UC2. Check my ticket | Code, place, time range and when to leave home: the web status page, or "Check my ticket" in USSD | Built: web, and USSD (#53) | FR02, FR04, USE05 |
| UC3. Cancel my ticket | Gives the place up. Only in the USSD menu; the web page has no cancel | Built (#53) | FR02 |
| UC4. Predict the wait | A time range, never one number | Built | FR08 |
| UC5. Get the come-now text | One SMS saying come now, timed from the travel band, sent through Nalo. The first text should also say why we hold the number | Built (#52, PR #110), except the purpose notice: today's text has the ticket code and clinic name only (`body()` in `backend/app/worker.py`) | FR09, SEC12, CON13 |
| UC6. Hold new texts | No new come-now text while the cloud can't see who staff have called | Built: the rule, and the worker that obeys it (#52) | FR24 |
| UC7. Get an update text | A new time range when the expected time moves 15 minutes or more | Not built (Should) | FR31 |
| UC8. Record whether a text arrived | The SMS gateway reports delivery, and a failed text shows on the board | Not built: the contract's report route takes Africa's Talking's format, and Nalo's differs. Today the board flags a text only when the worker gives up sending it | FR20 |
| UC9. Close the day at midnight | Every ticket still open at midnight is cancelled with reason `end_of_day` | Built | FR21 |

| Relationship | Type | Why | Requirement |
|---|---|---|---|
| UC1 to UC4 | «include» | Every new ticket shows a time range: the USSD ticket screen, the web page and the desk ticket all carry one | FR01, FR08 |
| UC2 to UC4 | «include» | Every check shows the current range | FR02, FR08 |
| UC5 to UC4 | «include» | The worker texts once the earliest predicted wait is at or below the top of the travel band, so every come-now decision asks the predictor | FR09 |
| UC7 to UC4 | «include» | An update text is sent only when the predicted start moves 15 minutes or more | FR31 |
| UC3 to UC2 | «extend» [picks Cancel on the check screen] | In the contract's menu, cancel is an option on the "Check my ticket" screen, so it happens only after a check | FR02 |
| UC6 to UC5 | «extend» [front desk board quiet or still replaying] | Holding is the exception to sending, and only under that condition. It matches the "Texts on hold?" diamond in [Figure AD-1](patient-visit.md) | FR24 |

- **The predictor is drawn as an actor, but C4 gives it no box of its own.** Both are true. In the code it runs inside the API ([level 3](../c4.md#level-3-components-of-the-api-and-the-worker)). It is drawn outside the use case boundary because it is a swappable component behind a port: the naive and M/M/c rules today, and Henry's learned model (#9) later, each answering the same question. Issue #85 asked for it as a system actor.
- **The clock is an actor** because UML draws a time-triggered goal that way. In the code no timer runs: the first request after midnight closes the old tickets.
- **A patient with no phone is not an actor here.** They never touch the system: records staff issue their ticket at the desk (Figure UC-2, FR05, ACC02).
- **SMS is outbound only** (CON13). Patients can't join, check or cancel by text, so no SMS line goes from a patient into a use case except receiving.

## Figure UC-2: clinic staff

**Figure UC-2:** what each kind of clinic staff does on the staff board. The roles follow the user stories (US06 to US16). Today every staff token can do every staff action: role-based login is designed in [#91](https://github.com/ASU-MICS-2028/se-company-a-capstone/issues/91), not built.

**Covers:** FR05, FR11, FR12, FR13, FR14, FR15, FR16, FR17, FR18, FR19, FR22, FR23, FR25, FR26, FR29, FR30, ACC02, SEC06, SEC07, UST02, UST03, USE01, USE06.

```mermaid
flowchart LR
    records["<b>Records staff</b><br/>[actor]<br/>front desk"]
    nurse["<b>Nurse</b><br/>[actor]"]
    admin["<b>Administrator</b><br/>[actor]"]

    subgraph twen ["Twɛn"]
        login(["UC10. Log in as my role"])
        desk(["UC11. Issue a desk ticket"])
        checkin(["UC12. Check a patient in"])
        callnext(["UC13. Call the next patient"])
        recall(["UC14. Recall a patient"])
        seen(["UC15. Mark seen"])
        missed(["UC16. Mark missed"])
        ahead(["UC17. Move a patient ahead"])
        cancel(["UC18. Cancel a ticket"])
        offline(["UC19. Keep the board<br/>running offline"])
        duty(["UC20. Set staff on duty"])
        status(["UC21. Set today's service<br/>status (Should)"])
        numbers(["UC22. See today's<br/>three numbers (Could)"])
    end

    records --- login
    nurse --- login
    admin --- login
    records --- desk
    records --- checkin
    records --- cancel
    records --- offline
    nurse --- checkin
    nurse --- callnext
    nurse --- seen
    nurse --- missed
    nurse --- ahead
    nurse --- status
    admin --- duty
    admin --- numbers

    recall -. "«extend»<br/>[the called patient does<br/>not come to the desk]" .-> callnext
    nurse --- recall

    classDef person fill:#08427b,stroke:#052e56,color:#ffffff
    classDef built fill:#ffffff,stroke:#1168bd,color:#000000
    classDef designed fill:#ffffff,stroke:#1168bd,color:#000000,stroke-dasharray:5 4
    class records,nurse,admin person
    class desk,checkin,callnext,recall,seen,missed,ahead,cancel,offline,duty built
    class login,status,numbers designed
    style twen fill:none,stroke:#1168bd,stroke-width:2px
```

### Key for Figure UC-2

| Use case | API operation | Built? | Requirements |
|---|---|---|---|
| UC10. Log in as my role | none yet: seeded staff tokens today | Designed (#91) | FR30, SEC06 |
| UC11. Issue a desk ticket | `createTicket`, online or offline (codes 901 to 999) | Built | FR05, FR23, ACC02, UST02, UST03 |
| UC12. Check a patient in | `markArrived` | Built | FR11, USE01 |
| UC13. Call the next patient | `callNext`, or `callTicket` from the board | Built | FR12, USE01 |
| UC14. Recall a patient | `recallTicket` | Built | FR15 |
| UC15. Mark seen | `markSeen` | Built | FR13 |
| UC16. Mark missed | `markNoShow`, after a confirm on the board | Built | FR14, USE06 |
| UC17. Move a patient ahead | `overridePosition`, with a reason from a fixed list | Built | FR16, UST03, SEC07 |
| UC18. Cancel a ticket | `cancelTicket` | API built; the board has no cancel button yet | FR17 |
| UC19. Keep the board running offline | the board's local copy and replay, `callTicket`, `occurredAt` | Built | FR22, FR23, FR25 |
| UC20. Set staff on duty | `updateClinicSettings` | API built; the board has no settings screen yet | FR19 |
| UC21. Set today's service status | `setServiceStatus` | Not built (Should, #54) | FR26 |
| UC22. See today's three numbers | none yet | Not built (Could) | FR29 |

| Relationship | Type | Why | Requirement |
|---|---|---|---|
| UC14 to UC13 | «extend» [the called patient does not come to the desk] | A recall only follows a call, and only when the patient doesn't answer. It matches the "Patient comes to the desk?" diamond in [Figure AD-1](patient-visit.md) | FR15 |

- **Every staff move is logged** with the staff user's id (`actorId`) in the event log, which the board polls to refresh (FR18, SEC07). That sits under every use case here, so it has no oval of its own.
- **Who may do what** is #91's job. The split drawn here (records staff at the desk, nurses at the consulting room, the administrator for settings and numbers) follows the user stories; it is not enforced yet.
- **Mark missed is never automatic** (FR10, FR14): it is a nurse's use case, not the system's. The board shows "Late" and "Text failed" to help the nurse decide.
