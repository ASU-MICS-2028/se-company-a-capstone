# Activity diagram: a patient's visit, from joining to being seen

**Status:** draft for [#85](https://github.com/ASU-MICS-2028/se-company-a-capstone/issues/85), part of [#7](https://github.com/ASU-MICS-2028/se-company-a-capstone/issues/7). See the [diagram list](README.md) for the other figures and the key to "built" and "designed".

An activity diagram is a flowchart of one piece of work: the steps, who does each, and the decisions that branch it ([flowchart with exception paths](../../../knowledge/flowchart-with-exception-paths.md)). This one follows a single patient through a day, including the unhappy paths: a failed text, a late patient, a missed call, a recall, a cancel and the midnight close. Where the state diagram ([Figure ST-1](ticket-states.md)) lists the allowed moves, this shows when and why each one happens.

## Figure AD-1: one patient's visit

**Figure AD-1:** a patient's visit from joining to being seen, with every way it can end. Dark blue steps are the patient's, mid blue are staff's, white are Twɛn's. Every step drawn is built: the texts since PR #110, which sends them through Nalo. Each diamond is a decision; the `extend` conditions in [Figures UC-1 and UC-2](use-cases.md) match the diamonds marked with a star.

**Covers:** FR01, FR02, FR03, FR05, FR06, FR09, FR10, FR11, FR12, FR13, FR14, FR15, FR17, FR20, FR21, FR24, UST01, UST07, USE05, USE06, ACC02.

```mermaid
flowchart TD
    start(("Start"))
    how{"How does the<br/>patient join?"}
    ussd["Dials the USSD code,<br/>picks a travel band"]
    web["Fills in the web page:<br/>phone number and travel band"]
    desk["Asks at the desk"]
    has{"Does the phone already<br/>hold an open ticket?"}
    same["USSD shows that ticket again.<br/>The web page says the number is<br/>in the queue and names nothing"]
    stay{"Will the patient leave<br/>and come back when texted?"}
    issued["Ticket issued: waiting.<br/>Code, place, time range and<br/>when to leave home are shown"]
    deskArrived["Desk ticket issued: arrived.<br/>Code written on a paper chit"]
    early{"Does the patient<br/>come in early?"}
    turn{"Earliest predicted wait<br/>at or below the top<br/>of the travel band?"}
    held{"Texts on hold? *<br/>Front desk board quiet<br/>or still replaying"}
    notified["Ticket notified. Come-now SMS<br/>queued, then sent. The hold<br/>window starts when it is sent"]
    textOk{"Did Nalo accept<br/>the text?"}
    textFailed["After five tries the text is failed.<br/>Board shows Text failed.<br/>Staff hold the place"]
    travel["Travels to the clinic"]
    inTime{"Checked in before<br/>the hold window ends?"}
    late["Board shows Late"]
    keep{"Staff: hold the place,<br/>or mark missed?"}
    checkin["Staff check the patient in:<br/>arrived, keeping the place in line"]
    callDesk["Staff tap Call next: the first<br/>arrived ticket in calling order<br/>is called to the desk"]
    answers{"Patient comes<br/>to the desk? *"}
    recallQ{"Staff: recall,<br/>or mark missed?"}
    recall["Recalled: back to arrived,<br/>behind everyone who is here now"]
    consult["Consultation"]
    seen["Staff mark seen"]
    endSeen(("Seen"))
    endMissed(("No-show"))
    endOne(("One ticket<br/>per phone"))

    start --> how
    how -- "Basic phone" --> ussd
    how -- "Smartphone" --> web
    how -- "No phone, or<br/>already at the clinic" --> desk
    ussd --> has
    web --> has
    has -- "Yes" --> same --> endOne
    has -- "No" --> issued
    desk --> stay
    stay -- "Yes: has a phone and<br/>picks a travel band" --> issued
    stay -- "No" --> deskArrived --> callDesk
    issued --> early
    early -- "Yes" --> checkin
    early -- "No" --> turn
    turn -- "Not yet: wait and<br/>check again in 2 s" --> early
    turn -- "Yes" --> held
    held -- "Yes: wait" --> held
    held -- "No" --> notified
    notified --> textOk
    textOk -- "No: try again after<br/>30 s, 1, 2 and 4 min" --> held
    textOk -- "No, the fifth time" --> textFailed -- "Place held until<br/>the patient comes" --> checkin
    textOk -- "Yes" --> travel
    travel --> inTime
    inTime -- "Yes" --> checkin
    inTime -- "No" --> late --> keep
    keep -- "Hold the place until<br/>the patient comes" --> checkin
    keep -- "Mark missed,<br/>after a confirm" --> endMissed
    checkin --> callDesk
    callDesk --> answers
    answers -- "Yes" --> consult --> seen --> endSeen
    answers -- "No" --> recallQ
    recallQ -- "Recall" --> recall --> callDesk
    recallQ -- "Mark missed" --> endMissed

    subgraph anytime ["At any step while the ticket is open"]
        cancelQ{"Patient picks Cancel in USSD *,<br/>or staff cancel?"}
        cancelled["Ticket cancelled"]
        midnight{"Midnight in Accra passes<br/>before the ticket closes?"}
        closed["The first request after midnight<br/>cancels it, reason end_of_day"]
        endCancelled(("Cancelled"))
        cancelQ -- "Yes" --> cancelled --> endCancelled
        midnight -- "Yes" --> closed --> endCancelled
    end

    classDef patient fill:#08427b,stroke:#052e56,color:#ffffff
    classDef staff fill:#438dd5,stroke:#2e6295,color:#ffffff
    classDef system fill:#ffffff,stroke:#1168bd,color:#000000
    classDef designed fill:#ffffff,stroke:#1168bd,color:#000000,stroke-dasharray:5 4
    classDef patientDesigned fill:#08427b,stroke:#9cc3ea,color:#ffffff,stroke-dasharray:5 4
    class web,desk,travel,consult,ussd patient
    class checkin,callDesk,recall,seen,textFailed,late,deskArrived staff
    class issued,same,closed,cancelled,notified system
    style anytime fill:none,stroke:#6b6b6b,stroke-dasharray:6 4
```

### Key for Figure AD-1

| Step or decision | What it means | Built? | Requirement |
|---|---|---|---|
| How does the patient join? | Three ways into one queue, in the order tickets are issued | Built: web, desk, and USSD (#53), which has not yet run through Africa's Talking | FR01, FR03, FR05, FR07 |
| Does the phone already hold an open ticket? | One open ticket per phone per clinic, whatever the channel. A desk ticket with a phone gets the same check, and staff are told which ticket the number holds | Built | FR06 |
| Will the patient leave and come back? | A desk patient with a phone can wait off site like a USSD patient (`waitOffSite`). Otherwise the ticket starts as arrived | Built | FR05, ACC02, UST02 |
| Earliest predicted wait at or below the top of the band? | The worker's rule for when to text: the low end of the predicted range against the top of the travel band (15, 30, 60 or 90 minutes), with no extra buffer. The patient's own travel band sets the timing | Built (#52, `backend/app/worker.py`) | FR09, UST01 |
| Texts on hold? * | While the front desk board is quiet for two minutes or still replaying taps, no new come-now text goes out | Built: the rule, and the worker that obeys it (#52) | FR24 |
| Did Nalo accept the text? | Nalo's answer to the send. A refused send is tried again after 30 s, 1, 2 and 4 minutes, and the fifth failure marks it failed. A failed text never costs the patient the place. Whether the text reached the phone needs delivery reports, which are not built | Built (#52, PR #110) | FR20, UST07 |
| Checked in before the hold window ends? | The hold window is the send time plus the top of the travel band plus the clinic's grace minutes | Built: the worker sets `holdUntil` when the text is sent (#52) | FR10, UST07 |
| Staff: hold the place, or mark missed? | Late is only a warning on the board. Missing a turn is always a staff decision, and the board asks for a confirm | Built | FR10, FR14, USE06 |
| Patient comes to the desk? * | After a call, staff wait for the patient. If they don't come, staff recall them or mark them missed | Built | FR12, FR14, FR15 |
| Patient picks Cancel in USSD *, or staff cancel? | The patient cancels from "Check my ticket" in USSD (the web page has no cancel). Staff can cancel a waiting, notified or arrived ticket | Built: staff cancel in the API, and the patient's cancel in USSD (#53) | FR02, FR17 |
| Midnight in Accra passes? | Every ticket still open at midnight closes as cancelled, reason `end_of_day`. A called ticket too | Built | FR21 |

- **The `anytime` box is an interruption.** Cancel and the midnight close can end the visit at any step, so drawing them from every step would hide the main path under crossing lines. The midnight close has no timer: the first read or write after midnight runs it.
- **Moving a patient ahead** (FR16) can also happen at any step while the ticket is in line. It changes the place, not the path, so it is not drawn.
- **Update texts** (FR31, a Should) would go out from the "Not yet" loop when the expected time moves 15 minutes or more. Not drawn.
- **Where the extend conditions live:** the three diamonds marked with a star match the three «extend» conditions in [UC-1 and UC-2](use-cases.md) (UC3, UC6 and UC14), as the team's rule asks ([include versus extend](../../../knowledge/include-versus-extend.md)).
