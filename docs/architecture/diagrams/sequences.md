# Sequence diagrams: join by USSD, the "come now" text, call next, and the offline replay

**Status:** draft for [#85](https://github.com/ASU-MICS-2028/se-company-a-capstone/issues/85), part of [#7](https://github.com/ASU-MICS-2028/se-company-a-capstone/issues/7). See the [diagram list](README.md) for the other figures and the key to "built" and "designed".

A sequence diagram shows who talks to whom, in what order, during one scenario ([note](../../../knowledge/sequence-diagram.md)). Time runs down the page and every message is numbered, so the Q&A can point at a step. The issue asked for three; the first is split in two (SD-1 and SD-2), because joining and texting happen minutes or hours apart and in different processes.

| Figure | Scenario | Built? |
|---|---|---|
| [SD-1](#figure-sd-1-join-the-queue-by-ussd) | A patient joins by USSD | **Built** in PR #105 (merged 6 Dec): the USSD adapter is [#53](https://github.com/ASU-MICS-2028/se-company-a-capstone/issues/53). The queue core and predictor it calls are built. No session has gone through Africa's Talking yet: the team has no account, so the route is tested by posting the same form fields (`test_ussd.py`, `scripts/ussd.sh`). |
| [SD-2](#figure-sd-2-the-come-now-text-through-the-outbox) | The "come now" text through the outbox and the worker | **Built** in PR #110 (merged 9 Dec, [#52](https://github.com/ASU-MICS-2028/se-company-a-capstone/issues/52)): the worker, and sending through Nalo. **Not built:** delivery reports. |
| [SD-3](#figure-sd-3-two-nurses-call-next-at-the-same-moment) | Two nurses call next at the same moment | **Built and tested** |
| [SD-4](#figure-sd-4-the-offline-board-replays-its-taps-on-reconnect) | The offline staff board replays its taps on reconnect | **Built and tested**, and the worker obeys the text hold (PR #110) |

## Figure SD-1: join the queue by USSD

**Figure SD-1:** a patient on a basic phone dials the clinic's code, picks a travel band and gets a ticket with a time range, in three screens. It matters because USSD is the only way in for a patient with no smartphone or data, and the gateway gives us 10 seconds per screen. **Built in PR #105** (#53, merged 6 Dec), to the contract's `ussdCallback`; this figure follows that code. Africa's Talking is drawn because the route follows its format, but no session has gone through it yet: the team has no account, so the demo plays these screens with `scripts/ussd.sh` (PR #109).

**Covers:** FR01, FR06, FR07, FR08, UST01, USE03, USE04, USE05, ACC01, NFR01, NFR03, NFR08, SEC08, CON08.

```mermaid
sequenceDiagram
    autonumber
    actor P as Patient<br/>(basic phone)
    participant AT as Africa's Talking<br/>(USSD gateway, sandbox)
    participant U as USSD adapter in the API<br/>(ussd_api.py)
    participant Q as Queue core<br/>(queue.py)
    participant PR as Predictor port<br/>(predictor.py)
    participant DB as PostgreSQL

    P->>AT: Dials the clinic's USSD code
    AT->>U: POST /gateway/{secret}/ussd (sessionId, phoneNumber, text empty)
    Note over U: Checks the path secret in constant time (403 if wrong).<br/>Logs the route template, never the secret.
    U-->>AT: CON Twen: clinic name. 1 Join the queue, 2 Check my ticket
    AT-->>P: Menu screen
    P->>AT: Picks 1
    AT->>U: POST /gateway/{secret}/ussd (text "1")
    U->>Q: Does this phone hold an active ticket?
    Q->>DB: Find the phone's open ticket at this clinic
    DB-->>Q: None
    U-->>AT: CON How long does it take you to get here? Four travel bands
    AT-->>P: Travel band screen
    P->>AT: Picks 3 (30 to 60 min)
    AT->>U: POST /gateway/{secret}/ussd (text "1*3")
    U->>DB: Claim the retry key: join plus a hash of the sessionId, scope ussd
    U->>Q: Issue a USSD ticket (phone, travel band 30_60)
    Q->>DB: Lock the clinic row first, close any ticket from an earlier day
    Q->>DB: Take the day's next number, insert the ticket (ussd, waiting),<br/>append a joined event (actor patient, no phone in it)
    Q->>PR: predict(snapshot), in the same process
    PR-->>Q: WaitRange (low and high minutes, method)
    Q->>DB: Commit, storing the answer under the retry key
    Q-->>U: Ticket B-047, 26th in line, expected 10:30 to 11:00
    U-->>AT: END Ticket B-047. 26th in line. Expected 10:30-11:00.<br/>Leave home by 09:30. We will SMS you when to leave.
    AT-->>P: Last screen, the session ends

    opt The gateway retries the last step, or the phone dials again
        U->>DB: Same session: the retry key returns the stored answer
        U->>Q: New session: does this phone hold an active ticket?
        Q-->>U: Yes, B-047
        U-->>AT: The same ticket, no second one
    end
```

### Notes on Figure SD-1

- **Each reply within 10 s, at most 160 characters** (NFR01, CON08). That is why the predictor runs in the same process with a 50 ms budget and a naive fallback (steps 18 and 19, NFR03): a network call to a model server could cost the patient the session.
- **No duplicates** (FR06, NFR08). Two guards (the `opt` box). A retried step in the same session gets the stored answer, through a retry key made from the session id (step 14), the same `Idempotency-Key` table the board uses. A new session from a phone that already holds an open ticket, from any channel, is shown that ticket. The phone rule alone is not enough: a late retry that arrives after the first ticket was closed would issue a second one (PR #105's guard test shows it). A unique index in the database catches two joins from the same phone at the same instant.
- **No language screen:** with [English only](../../../decisions/2026-12-03-english-only-twi-is-a-future-feature.md), PR #105 drops it (USE03) and contract v0.2.2 says so, so joining takes the three screens drawn. "Check my ticket" and "Cancel" are the same exchange with a different menu choice (FR02). The ticket screen's "Leave home by" line comes from the [button phones get everything](../../../decisions/2026-12-03-button-phones-get-everything-smartphones-get.md) decision (USE05); contract v0.2.2's example has it (PR #105).
- **The web join** follows the same steps 15 to 21 through `POST /clinics/{clinicId}/web-tickets` (built, FR03). It adds rate limits (NFR19) and answers 409 without naming the existing ticket (SEC04).

## Figure SD-2: the "come now" text through the outbox

**Figure SD-2:** how a waiting patient gets the "come now" text. The worker decides when, queues the message in the same transaction that marks the ticket `notified`, then sends it in a separate step. It matters because the SMS provider is slow or down at times, and this design means no request ever waits on it and no message is lost: it is sent at least once. **Built** ([#52](https://github.com/ASU-MICS-2028/se-company-a-capstone/issues/52), [PR #110](https://github.com/ASU-MICS-2028/se-company-a-capstone/pull/110)), from the [outbox worker decision](../../../decisions/2026-11-24-outbox-worker-is-a-separate-polling-process.md) and the data model's `sms_outbox`; this figure follows `backend/app/worker.py`. Texts go out through **Nalo**, not Africa's Talking: the team has a Nalo account and an approved sender ID, and no Africa's Talking account. **Not built:** delivery reports (the last note in the figure).

**Covers:** FR09, FR10, FR20, FR24, NFR04, NFR09, UST07, CON13.

```mermaid
sequenceDiagram
    autonumber
    participant W as Outbox worker<br/>(worker.py)
    participant PR as Predictor port<br/>(predictor.py)
    participant DB as PostgreSQL
    participant N as Nalo<br/>(SMS gateway)
    actor P as Patient's phone
    participant API as API
    participant B as Staff board

    loop Every 2 s
        Note over W,DB: Step A, for each clinic: decide and queue, in one transaction
        W->>DB: Lock the clinic row. Are texts on hold?
        alt Texts on hold (front desk board quiet for 2 min, or taps still to send)
            Note over W: Queue nothing for this clinic
        else Not on hold
            W->>DB: Read the waiting tickets that have a phone and a travel band
            W->>PR: predict(snapshot) for each one
            PR-->>W: WaitRange
            opt Earliest predicted wait at or below the top of the travel band
                W->>DB: Move the ticket to notified, only if it is still waiting
                W->>DB: Append the notified event, insert the outbox row (queued).<br/>Its key: ticket id, event type and event seq
            end
        end
        W->>DB: Commit
        Note over W,DB: Step B: send, never inside a transaction that holds the clinic
        loop Until no message is due
            W->>DB: Claim the next due row of a clinic whose texts are not held<br/>(FOR NO KEY UPDATE SKIP LOCKED), push its next try 2 min ahead,<br/>read the phone and status from the ticket, commit
            alt The ticket moved on (arrived or cancelled)
                W->>DB: Mark the row failed, with no retry. Nothing is sent
            else Still notified
                W->>N: Send the SMS (HTTPS POST, JSON), with no transaction open
                alt Nalo accepts it (status 1701)
                    N-->>W: Job id
                    W->>DB: Lock the clinic, then the row: sent, with the job id.<br/>First send sets holdUntil. Append sms_updated. Commit
                    N->>P: Come now SMS
                else Refused, unreachable or timed out
                    W->>DB: Attempts plus 1, still queued, next try after 30 s, 1, 2 or 4 min.<br/>The fifth failure marks it failed and appends sms_updated
                end
            end
        end
    end
    Note over N,API: Delivery reports are not built. The contract's route takes<br/>Africa's Talking's format, and Nalo's differs. A sent text stays sent
    B->>API: GET /clinics/{clinicId}/events?after=seq (every 15 s)
    API-->>B: The sms_updated event
    Note over B: A failed text shows "Text failed", so staff hold the place
```

### Notes on Figure SD-2

- **The worker, not the API, moves a ticket to `notified`** (steps 5 and 6). The API only records joins and staff moves; the worker is the part that decides when to text, which makes it more of a mediator than a plain observer ([style decision](../../../decisions/2026-11-24-architecture-modular-monolith-with-hexagonal-core.md)).
- **When to text** (step 4's answer): once the low end of the predicted range is at or below the top of the patient's travel band (15, 30, 60 or 90 minutes). There is no extra buffer.
- **What stops a second text for one visit** is the guarded move in step 5: it changes the ticket only if it is still `waiting`, so a ticket gets at most one "come now" row. The unique key on the row stops a second row for the same event. Tested by `test_the_first_in_line_gets_one_come_now_text`.
- **Two workers never send the same message:** the claim (step 8) skips a row another worker holds, and pushes the row's next try 2 minutes ahead. Tested by `test_two_workers_never_claim_the_same_text`.
- **What can still send it twice:** the worker crashes after Nalo accepts the message (step 11) but before its own commit (step 12), or the call in step 10 times out after Nalo already sent it, so step 14 schedules a retry. So delivery is **at least once**, and the paper never promises a single send. The fault-injection test that would count duplicates (NFR09) is not built yet (PR #110).
- **Why the send is outside the transaction** ([every write locks the clinic first](../../../decisions/2026-12-01-every-write-locks-the-clinic-first.md)): while a transaction holds the clinic row, every other write for the clinic waits. A Nalo call can take up to 30 s (the timeout in `backend/app/sms.py`); inside that transaction, it would freeze the board.
- **The hold** (FR24) is checked twice: step 1 queues nothing for a held clinic, and the claim in step 8 skips its rows. The rule is `texts_on_hold` in `backend/app/queue.py` (tested by `test_the_worker_asks_texts_on_hold`), and the worker obeys it (`test_no_text_while_the_board_still_has_taps_to_send`). SD-4 shows when a hold starts and ends.
- **A patient who arrives first gets no text** (step 9, data model open question 10). Tested by `test_a_patient_who_arrives_first_gets_no_text`.
- **SMS is outbound only** (CON13): the patient can't reply. They check, cancel or come early through USSD, the web page or the desk.
- **Update texts** (FR31, a Should) would use the same outbox with their own key, when the expected time moves by 15 minutes or more. Not drawn, not built.

## Figure SD-3: two nurses call next at the same moment

**Figure SD-3:** two nurses tap "Call next patient" within a moment of each other. Every write locks the clinic's row first, so the two requests take turns, and they call two different patients in calling order. It matters because calling the same patient twice, or skipping one, is the failure staff would notice first. **Built and tested** (`test_two_nurses_calling_next_at_the_same_moment_call_different_patients`, `test_call_next_never_skips_a_patient_another_write_holds`).

**Covers:** FR12, FR18, FR22, NFR02, NFR08, SEC07.

```mermaid
sequenceDiagram
    autonumber
    actor NA as Nurse A
    actor NB as Nurse B
    participant RA as API: request A
    participant RB as API: request B
    participant DB as PostgreSQL

    par Both tap "Call next patient"
        NA->>RA: POST /clinics/{clinicId}/queue/call-next (Idempotency-Key kA)
    and
        NB->>RB: POST /clinics/{clinicId}/queue/call-next (Idempotency-Key kB)
    end
    RA->>DB: Claim key kA
    RA->>DB: Lock the clinic row (FOR NO KEY UPDATE), close any earlier day
    RB->>DB: Claim key kB
    RB->>DB: Lock the clinic row
    Note over RB,DB: B waits here until A commits
    RA->>DB: First arrived ticket in calling order: lock it, set called (B-047)
    RA->>DB: Append the called event (next seq, actorId of nurse A),<br/>store the answer under kA, commit
    RA-->>NA: 200, B-047 called
    DB-->>RB: The clinic row is B's now
    alt B sent call-next
        RB->>DB: First arrived ticket is now B-049: lock it, set called
        RB->>DB: Append the called event (actorId of nurse B), store the answer, commit
        RB-->>NB: 200, B-049 called
    else Nobody else has arrived
        RB-->>NB: 204, nobody to call
    else B's board sent POST /tickets/{B-047}/call (what the board does today)
        RB->>DB: B-047 is already called: a repeat, nothing changes or is logged
        RB-->>NB: 200, B-047 unchanged. Nurse B taps again after the refresh
    end

    opt Nurse A's reply was lost, and the board resends with kA
        NA->>RA: POST call-next (Idempotency-Key kA again)
        RA->>DB: kA was already used for this same request
        RA-->>NA: The stored answer: B-047. Nobody else is called
    end
```

### Notes on Figure SD-3

- **Why B waits instead of skipping** ([decision](../../../decisions/2026-12-01-every-write-locks-the-clinic-first.md)): the first design used `SKIP LOCKED`, which skips any ticket another write holds, even a double tap that changes nothing. Joseph's review showed it calling patient 2 before patient 1. Every write already waits at the clinic row for the next event number, so waiting costs nothing new.
- **One lock order for every write:** the idempotency key, the clinic, the day's ticket counter, then the ticket. Two writes can't each hold what the other wants, so they can't deadlock ([deadlock](../../../knowledge/deadlock.md)).
- **What the board sends today.** The staff board (#10) picks the first arrived ticket from its own copy and sends `POST /tickets/{ticketId}/call`, online and offline alike, so the patient called in the system is the one called in the room. It goes through the same clinic lock. If both boards picked B-047, nurse B's tap waits, finds B-047 already called, and gets 200 with B-047 unchanged (the last `alt` branch): nobody is called twice, but nurse B must tap again for B-049. `call-next` stays in the contract and in the API.
- **Who did it** (SEC07): each event carries the staff user from the token (`actorId`).

## Figure SD-4: the offline board replays its taps on reconnect

**Figure SD-4:** the clinic's internet drops. The front desk board keeps working from a copy on the laptop, saves every tap, and sends them in order when the connection is back. It matters because staff face outages every week (F11), and the paper's availability figure for the board path assumes this works (NFR06). **Built and tested** (frontend `frontend/src/offline/sync.ts`; backend `test_an_outage_replayed_in_order_and_then_replayed_again`), from [Kobina's design](../../../decisions/2026-11-30-offline-staff-board-works-from-a-local-copy-and-replays-on-reconnect.md) and the [backend rules](../../../decisions/2026-12-01-offline-replay-backend-rules.md).

**Covers:** FR21, FR22, FR23, FR24, FR25, NFR06, NFR08, NFR10.

```mermaid
sequenceDiagram
    autonumber
    actor RS as Records staff<br/>(front desk)
    participant BD as Staff board<br/>(browser app, PWA)
    participant IDB as Local copy and outbox<br/>(IndexedDB on the laptop)
    participant API as API
    participant DB as PostgreSQL

    Note over BD,API: 10:42 the clinic's internet goes down
    BD-xAPI: Refresh every 15 s: GET the clinic, the queue and new events
    BD->>BD: Shows "Offline since 10:42" over the saved copy
    Note over API,DB: Two minutes with no poll from the front desk board:<br/>the next check records texts_held, and new come-now texts wait.<br/>USSD and web patients still join in the cloud.
    RS->>BD: Check in B-050
    BD->>IDB: Save the tap (own key, occurredAt 10:45), apply it to the copy
    RS->>BD: Call next patient
    BD->>IDB: Pick the first arrived ticket in the copy (B-047),<br/>save a call tap (own key, occurredAt 10:47)
    RS->>BD: New walk-in
    BD->>IDB: Save a create tap: a new UUID, code B-901 from the offline block,<br/>own key, occurredAt 10:50
    Note over RS,BD: Each tap shows at once: "Saved on this laptop"
    Note over BD,API: 11:30 the connection is back
    loop Each saved tap, oldest first, one at a time, with the same key every time
        BD->>API: The tap's request, with its Idempotency-Key and occurredAt
        API->>DB: Claim the key, lock the clinic then the ticket,<br/>check occurredAt, apply the move, append the event, commit
        alt Applied
            API-->>BD: 200 or 201
            BD->>IDB: Remove it from the outbox
        else Already done (a resend after a lost reply, or the same move made online)
            API-->>BD: The stored answer, or 200 unchanged
            BD->>IDB: Remove it from the outbox
        else Refused by the state table, or the code is taken
            API-->>BD: 409 with the ticket as it is now
            BD->>IDB: Move it to "Couldn't apply after the outage"
        else No answer, or 5xx
            BD->>BD: Back to offline. Keep this tap and every later one
        end
    end
    BD->>API: GET the queue, and GET /clinics/{clinicId}/events?after=seq with pending=0
    API->>DB: Record the front desk board as seen with nothing pending.<br/>Texts resume (texts_resumed event)
    API-->>BD: Today's queue and the events since seq
    BD->>IDB: Save the new copy. The board is online again

    opt The connection came back after midnight
        BD->>IDB: Send none of yesterday's taps. List each once as "from yesterday",<br/>then clear yesterday's copy (FR21)
    end
```

### Notes on Figure SD-4

- **One path online and offline.** Every tap, online too, is saved as a command first and then sent ([command pattern](../../../knowledge/command-pattern.md)). Offline, the sending just waits, so there is one way of working to test.
- **Why replay is safe** (NFR08, NFR10): each tap keeps the key it got when staff tapped. A tap sent twice happens once. Every tap ends up applied or listed for staff; none is dropped (the four `alt` branches).
- **Why "call" and not "call next"** (step 6): the cloud's order now includes patients who joined during the outage. Replaying "call next" could call someone else; `POST /tickets/{ticketId}/call` calls the one staff called in the room (FR22).
- **Walk-ins offline** (FR23): codes 901 to 999 are the offline block, and the cloud's counter stops at 900, so the two never meet. Only the front desk board issues tickets offline, so two laptops can't both hand out B-901.
- **A walk-in made at 10:50 stands in line at 10:50**, not behind everyone who joined during the outage, because the ticket's place comes from its `occurredAt`.
- **When texts are held** (FR24). The hold starts once the front desk board has been quiet for two minutes. It ends at the first events poll that says `pending=0`. The board polls only after its outbox has drained, so in practice that poll comes right after the replay. The cloud then texts from a queue that includes the replayed taps.
- **Midnight** (FR21): a tap from a closed day is never sent. If one were, the API would refuse it with 409 `day-closed`, so a replay can't reopen a ticket the midnight close ended.
- **The app itself opens offline:** a service worker (`frontend/public/sw.js`) caches the app's files, so a reload during the outage still shows the board.
