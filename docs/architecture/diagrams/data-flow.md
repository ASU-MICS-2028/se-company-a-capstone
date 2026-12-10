# Component interaction and data flow: what crosses each boundary, and where phone numbers live

**Status:** draft for [#85](https://github.com/ASU-MICS-2028/se-company-a-capstone/issues/85), part of [#7](https://github.com/ASU-MICS-2028/se-company-a-capstone/issues/7). See the [diagram list](README.md) for the other figures and the key to "built" and "designed".

The C4 views ([c4.md](../c4.md)) say what talks to what. This view says **what data** crosses each line, and marks the **trust boundaries**: the edges between places we control (our host, the clinic laptop) and places we don't (the patient's phone, the mobile network, Africa's Talking and Nalo). The one piece of personal data Twɛn keeps is the patient's phone number, so the second half of this page lists every place it can be, and for how long. That is what Ghana's Data Protection Act (Act 843) and the paper's ethics section ask us to show (CON12).

## Figure DF-1: data across the boundaries

**Figure DF-1:** the data on each arrow between the patient's phone, the two gateways (Africa's Talking for USSD, Nalo for SMS), the demo host and the clinic laptop. A solid arrow is built; a dotted arrow is designed, not built yet. Each dashed box is a trust boundary. **Full phone** means the whole number; **masked phone** means the contract's form, `+233 24*****11`.

**Covers:** NFR17, NFR18, SEC01, SEC02, SEC03, SEC04, SEC05, SEC08, SEC10, SEC12, CON12, CON15.

```mermaid
flowchart TB
    subgraph phones ["Patient's phone (not ours)"]
        basic["<b>Basic phone</b><br/>USSD and SMS"]
        browser["<b>Smartphone browser</b><br/>patient web page.<br/>Keeps only the language choice"]
    end

    subgraph provider ["Mobile network and the gateways (not ours)"]
        at["<b>Africa's Talking</b><br/>USSD, sandbox.<br/>No account yet"]
        nalo["<b>Nalo</b><br/>SMS"]
    end

    subgraph host ["Demo host (ours, planned)"]
        api["<b>API</b><br/>queue core and<br/>the USSD route"]
        worker["<b>Outbox worker</b>"]
        db[("<b>PostgreSQL 16</b><br/>tickets.phone: the only<br/>stored full phone")]
    end

    subgraph clinic ["Clinic laptop (ours)"]
        board["<b>Staff board</b><br/>browser app"]
        idb[("<b>IndexedDB</b><br/>today's queue copy<br/>and unsent taps")]
    end

    basic -- "1. Menu choices<br/>[USSD over the mobile network]" --> at
    at -- "2. Full phone (from the network),<br/>session id, menu choices<br/>[HTTPS form POST, secret in the path]" --> api
    api -- "3. Ticket code, place, time range.<br/>No phone<br/>[plain-text reply]" --> at
    browser -- "4. Full phone (typed, not verified),<br/>travel band, language<br/>[HTTPS, JSON]" --> api
    api -- "5. Ticket id (the private link), code,<br/>place, time range, masked phone<br/>[HTTPS, JSON]" --> browser
    api -- "6. Full phone into tickets.phone.<br/>Events never carry a phone<br/>[SQL, Compose network only]" --> db
    worker -- "7. Reads the full phone from the ticket<br/>at send time. The outbox row holds<br/>the message text, no phone [SQL]" --> db
    worker -- "8. Full phone, message text, API key<br/>[HTTPS POST, JSON, to Nalo]" --> nalo
    nalo -- "9. Come-now SMS<br/>[SMS over the mobile network]" --> basic
    nalo -. "10. Delivery report<br/>[designed, not built]" .-> api
    board -- "11. Staff token, taps with key and occurredAt.<br/>A desk ticket may carry a full phone<br/>[HTTPS, JSON]" --> api
    api -- "12. Tickets with masked phones, events,<br/>priority reasons (staff only)<br/>[HTTPS, JSON]" --> board
    board -- "13. Masked phones only, except<br/>an unsent walk-in's number" --> idb

    classDef ours fill:#438dd5,stroke:#2e6295,color:#ffffff
    classDef oursDesigned fill:#438dd5,stroke:#9cc3ea,color:#ffffff,stroke-dasharray:5 4
    classDef notOurs fill:#6b6b6b,stroke:#4d4d4d,color:#ffffff
    class api,worker,db,board,idb ours
    class basic,browser,at,nalo notOurs
    style phones fill:none,stroke:#6b6b6b,stroke-dasharray:6 4
    style provider fill:none,stroke:#6b6b6b,stroke-dasharray:6 4
    style host fill:none,stroke:#1168bd,stroke-width:2px,stroke-dasharray:6 4
    style clinic fill:none,stroke:#1168bd,stroke-width:2px,stroke-dasharray:6 4
```

### Key for Figure DF-1

- **Only arrow 10 is dotted:** delivery reports are not built, because the contract's report route takes Africa's Talking's format and Nalo's differs. The rest is built: USSD (#53, PR #105) and the worker with Nalo (#52, PR #110). Arrows 1 to 3 follow Africa's Talking's format, but no session has gone through it yet: the team has no account, so the route is tested by posting the same form fields (`scripts/ussd.sh`, PR #109).
- **What never crosses a boundary:** a symptom, a diagnosis or a name (SEC01). Twɛn never asks for them. Priority reasons (`pregnant`, `older_person` and so on) go only to staff (arrow 12), never to the web page, USSD or SMS (SEC03).
- **A full phone leaves our host in one direction only:** to Nalo, to send a text (arrow 8). Nalo wants it as digits with the country code and no `+` (`to_msisdn` in `backend/app/sms.py`). Every answer to a browser carries the masked form (arrows 5 and 12, SEC02, NFR18).
- **The web phone number is not verified** (arrow 4). So a web join that finds an open ticket for that number says nothing about it (SEC04), and the status page needs the random ticket id, not the phone (SEC05).
- **Encryption in transit** (SEC10): every arrow between machines is HTTPS, except the mobile network's own USSD and SMS legs (1 and 9), which we don't control. PostgreSQL is reachable only on the Compose network, not from the internet.
- **Where the secrets go:** the gateway secret sits in the USSD callback path (arrow 2). The contract says logs must record the route template, never the raw path (SEC08), and the API's access log does: it shows `/gateway/{secret}/...` (`backend/app/gateway.py`). Nalo's API key goes in the body of each send (arrow 8). It comes from `backend/.env`, which git ignores, and is never logged.

## Where the phone number lives, and for how long

| Place | What it holds | How long | Built? |
|---|---|---|---|
| `tickets.phone` in PostgreSQL (demo host) | The full number, once per ticket. The only stored copy | Needed while the ticket is open. The [retention decision](../../../decisions/2026-12-03-keep-phone-numbers-30-days-then-remove-them.md) (proposed) removes it 30 days after the service day and keeps the ticket history without it (NFR17, CON15) | Stored: built. Removal: [#107](https://github.com/ASU-MICS-2028/se-company-a-capstone/issues/107) adds an hourly clean-up to the outbox worker that blanks the phone on closed tickets older than 30 days. Until it merges, numbers stay |
| `events` in PostgreSQL | Never a phone. Staff ids, priority reasons, step times | Kept as history, behind staff access control | Built |
| `sms_outbox` in PostgreSQL | The message text (ticket code and clinic name). The phone is read from the ticket at send time, never copied | As long as the ticket's history | Built (#52, migration `0004`) |
| `idempotency_keys` in PostgreSQL | The stored answer (masked phone only) and a SHA-256 of the request. For a join, the hashed request includes the full phone | A key is reused after 24 hours. #107's hourly clean-up deletes older keys; until it merges, old rows stay (data model, open question 7) | Built |
| API process memory (`backend/app/limits.py`) | A SHA-256 of the phone, as the per-phone rate-limit key | The current hour; gone on restart | Built |
| Logs | No full phone: database errors are stripped of row values (`backend/app/db.py`), the development PostgreSQL logs in its short form (`log_error_verbosity=terse` in `backend/compose.yaml`), the access log hides the gateway secret (`backend/app/gateway.py`), and the worker logs the message id, never the number | As long as the host keeps logs | Built for the API, the worker and the development database. The demo Compose file: planned (#113) |
| Staff board's IndexedDB (clinic laptop) | Masked phones. A full phone only inside an unsent walk-in tap, removed once it is sent or refused | Cleared the first time the board opens on a new day | Built |
| Patient's browser | The private ticket link (in the browser history) and the language choice. The page shows the masked phone | Until the patient clears it. The link stops working at midnight (SEC05) | Built |
| Africa's Talking | The phone in each USSD session | Their policy, outside our control. Sandbox only (CON02) | No account yet, so no number has gone through it |
| Nalo | The full phone and message text of each SMS | Their policy, outside our control. These are real texts to real phones, which CON02 (sandbox only) does not yet allow for | Built (#52, PR #110) |
| ngrok (development only) | Callbacks pass through ngrok's servers, so the sandbox's test phone numbers do too | ngrok's policy | Not set up yet |

- **Hashes are not anonymous.** A SHA-256 of a Ghana mobile number can be reversed by trying all of them, which is why the team chose to remove numbers rather than hash them ([decision](../../../decisions/2026-12-03-remove-phone-numbers-instead-of-hashing-them.md)). The two hashes above are short-lived or unread, but they are personal data while they exist. That is why #107's clean-up deletes old `idempotency_keys` rows too.
- **The purpose notice** (SEC12): the web join page (built) says what the number is for and when it is removed, before the patient sends it (arrow 4). USSD and desk patients are meant to get it in their first text (arrow 8), so a USSD patient reads it after joining, not before. **Not built:** the text the worker sends today has the ticket code and clinic name only (`body()` in `backend/app/worker.py`).
