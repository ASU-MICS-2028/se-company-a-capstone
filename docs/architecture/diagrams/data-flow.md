# Component interaction and data flow: what crosses each boundary, and where phone numbers live

**Status:** draft for [#85](https://github.com/ASU-MICS-2028/se-company-a-capstone/issues/85), part of [#7](https://github.com/ASU-MICS-2028/se-company-a-capstone/issues/7). See the [diagram list](README.md) for the other figures and the key to "built" and "designed".

The C4 views ([c4.md](../c4.md)) say what talks to what. This view says **what data** crosses each line, and marks the **trust boundaries**: the edges between places we control (our host, the clinic laptop) and places we don't (the patient's phone, the mobile network, Africa's Talking). The one piece of personal data Twɛn keeps is the patient's phone number, so the second half of this page lists every place it can be, and for how long. That is what Ghana's Data Protection Act (Act 843) and the paper's ethics section ask us to show (CON12).

## Figure DF-1: data across the boundaries

**Figure DF-1:** the data on each arrow between the patient's phone, Africa's Talking, the demo host and the clinic laptop. A solid arrow is built; a dotted arrow is designed, not built yet. Each dashed box is a trust boundary. **Full phone** means the whole number; **masked phone** means the contract's form, `+233 24*****11`.

**Covers:** NFR17, NFR18, SEC01, SEC02, SEC03, SEC04, SEC05, SEC08, SEC10, SEC12, CON12, CON15.

```mermaid
flowchart TB
    subgraph phones ["Patient's phone (not ours)"]
        basic["<b>Basic phone</b><br/>USSD and SMS"]
        browser["<b>Smartphone browser</b><br/>patient web page.<br/>Keeps only the language choice"]
    end

    subgraph provider ["Mobile network and Africa's Talking (not ours)"]
        at["<b>Africa's Talking</b><br/>sandbox"]
    end

    subgraph host ["Demo host (ours, planned)"]
        api["<b>API</b><br/>queue core, USSD and<br/>delivery report routes"]
        worker["<b>Outbox worker</b><br/>[designed, issue 52]"]
        db[("<b>PostgreSQL 16</b><br/>tickets.phone: the only<br/>stored full phone")]
    end

    subgraph clinic ["Clinic laptop (ours)"]
        board["<b>Staff board</b><br/>browser app"]
        idb[("<b>IndexedDB</b><br/>today's queue copy<br/>and unsent taps")]
    end

    basic -. "1. Menu choices<br/>[USSD over the mobile network]" .-> at
    at -. "2. Full phone (from the network),<br/>session id, menu choices<br/>[HTTPS form POST, secret in the path]" .-> api
    api -. "3. Ticket code, place, time range.<br/>No phone<br/>[plain-text reply]" .-> at
    browser -- "4. Full phone (typed, not verified),<br/>travel band, language<br/>[HTTPS, JSON]" --> api
    api -- "5. Ticket id (the private link), code,<br/>place, time range, masked phone<br/>[HTTPS, JSON]" --> browser
    api -- "6. Full phone into tickets.phone.<br/>Events never carry a phone<br/>[SQL, Compose network only]" --> db
    worker -. "7. Reads the full phone from the ticket<br/>at send time. The outbox row holds<br/>the message text, no phone [SQL]" .-> db
    worker -. "8. Full phone and message text<br/>[HTTPS, SMS API]" .-> at
    at -. "9. Come-now SMS<br/>[SMS over the mobile network]" .-> basic
    at -. "10. Delivery report: message id,<br/>status, phone<br/>[HTTPS form POST, secret in the path]" .-> api
    board -- "11. Staff token, taps with key and occurredAt.<br/>A desk ticket may carry a full phone<br/>[HTTPS, JSON]" --> api
    api -- "12. Tickets with masked phones, events,<br/>priority reasons (staff only)<br/>[HTTPS, JSON]" --> board
    board -- "13. Masked phones only, except<br/>an unsent walk-in's number" --> idb

    classDef ours fill:#438dd5,stroke:#2e6295,color:#ffffff
    classDef oursDesigned fill:#438dd5,stroke:#9cc3ea,color:#ffffff,stroke-dasharray:5 4
    classDef notOurs fill:#6b6b6b,stroke:#4d4d4d,color:#ffffff
    class api,db,board,idb ours
    class worker oursDesigned
    class basic,browser,at notOurs
    style phones fill:none,stroke:#6b6b6b,stroke-dasharray:6 4
    style provider fill:none,stroke:#6b6b6b,stroke-dasharray:6 4
    style host fill:none,stroke:#1168bd,stroke-width:2px,stroke-dasharray:6 4
    style clinic fill:none,stroke:#1168bd,stroke-width:2px,stroke-dasharray:6 4
```

### Key for Figure DF-1

- **Arrows 1 to 3 and 7 to 10 are dotted** because USSD (#53) and the outbox worker and SMS (#52) are not built. Arrows 4 to 6 and 11 to 13 are built.
- **What never crosses a boundary:** a symptom, a diagnosis or a name (SEC01). Twɛn never asks for them. Priority reasons (`pregnant`, `older_person` and so on) go only to staff (arrow 12), never to the web page, USSD or SMS (SEC03).
- **A full phone leaves our host in one direction only:** to Africa's Talking, to send a text (arrow 8). Every answer to a browser carries the masked form (arrows 5 and 12, SEC02, NFR18).
- **The web phone number is not verified** (arrow 4). So a web join that finds an open ticket for that number says nothing about it (SEC04), and the status page needs the random ticket id, not the phone (SEC05).
- **Encryption in transit** (SEC10): every arrow between machines is HTTPS, except the mobile network's own USSD and SMS legs (1 and 9), which we don't control. PostgreSQL is reachable only on the Compose network, not from the internet.
- **Where the secret goes:** the gateway secret sits in the callback path (arrows 2 and 10). The contract says logs must record the route template, never the raw path (SEC08).

## Where the phone number lives, and for how long

| Place | What it holds | How long | Built? |
|---|---|---|---|
| `tickets.phone` in PostgreSQL (demo host) | The full number, once per ticket. The only stored copy | Needed while the ticket is open. The [retention decision](../../../decisions/2026-12-03-keep-phone-numbers-30-days-then-remove-them.md) (proposed) removes it 30 days after the service day and keeps the ticket history without it (NFR17, CON15) | Stored: built. Removal: **not built**, no clean-up job yet, so today numbers stay |
| `events` in PostgreSQL | Never a phone. Staff ids, priority reasons, step times | Kept as history, behind staff access control | Built |
| `sms_outbox` in PostgreSQL | The message text (code, time range, clinic name). The phone is read from the ticket at send time, never copied | As long as the ticket's history | Designed (#52) |
| `idempotency_keys` in PostgreSQL | The stored answer (masked phone only) and a SHA-256 of the request. For a join, the hashed request includes the full phone | A key is reused after 24 hours, but no job deletes old rows yet (data model, open question 7) | Built |
| API process memory (`backend/app/limits.py`) | A SHA-256 of the phone, as the per-phone rate-limit key | The current hour; gone on restart | Built |
| Logs | No full phone: database errors are stripped of row values (`backend/app/db.py`), and the development PostgreSQL logs in its short form (`log_error_verbosity=terse` in `backend/compose.yaml`) | As long as the host keeps logs | Built for the API and the development database. The demo Compose file and the gateway path logging: designed (#52, #53) |
| Staff board's IndexedDB (clinic laptop) | Masked phones. A full phone only inside an unsent walk-in tap, removed once it is sent or refused | Cleared the first time the board opens on a new day | Built |
| Patient's browser | The private ticket link (in the browser history) and the language choice. The page shows the masked phone | Until the patient clears it. The link stops working at midnight (SEC05) | Built |
| Africa's Talking | The full phone and message text of each SMS, and the phone in each USSD session | Their policy, outside our control. Sandbox only, no real handsets (CON02) | Designed (#52, #53) |
| ngrok (development only) | Callbacks pass through ngrok's servers, so the sandbox's test phone numbers do too | ngrok's policy | Not set up yet |

- **Hashes are not anonymous.** A SHA-256 of a Ghana mobile number can be reversed by trying all of them, which is why the team chose to remove numbers rather than hash them ([decision](../../../decisions/2026-12-03-remove-phone-numbers-instead-of-hashing-them.md)). The two hashes above are short-lived or unread, but they are personal data while they exist, and the 30-day clean-up should cover `idempotency_keys` too.
- **The purpose notice** (SEC12): the web join page (built) says what the number is for and when it is removed, before the patient sends it (arrow 4). USSD and desk patients get it in their first text (arrow 8), so a USSD patient reads it after joining, not before.
