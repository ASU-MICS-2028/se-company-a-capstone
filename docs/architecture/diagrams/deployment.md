# Deployment diagrams: where each part runs, in development and for the demo

**Status:** draft for [#85](https://github.com/ASU-MICS-2028/se-company-a-capstone/issues/85) and [#48](https://github.com/ASU-MICS-2028/se-company-a-capstone/issues/48), part of [#7](https://github.com/ASU-MICS-2028/se-company-a-capstone/issues/7). See the [diagram list](README.md) for the other figures and the key to "built" and "designed". The assumptions behind these figures, and what happens when a part is down, are in [c4.md, Deployment assumptions](../c4.md#deployment-assumptions).

A deployment diagram shows the machines and the processes running on each, and the network links between them. The C4 container view says *what* runs; this says *where*. It follows the [hosting decision](../../../decisions/2026-11-24-dev-tunnel-and-an-always-on-free-demo-host.md) (proposed): develop on a laptop with an ngrok tunnel for Africa's Talking's callbacks, and demo on one always-on free virtual machine. Updated on 10 Dec ([#112](https://github.com/ASU-MICS-2028/se-company-a-capstone/issues/112)): the outbox worker runs, and texts go out through Nalo, not Africa's Talking ([PR #110](https://github.com/ASU-MICS-2028/se-company-a-capstone/pull/110)).

## Figure DP-1: development, today

**Figure DP-1:** one developer's laptop runs the whole system, the outbox worker included. Texts go out to Nalo over HTTPS; Nalo never calls back, so sending needs no public address. Only Africa's Talking's USSD callback would need one, through the ngrok tunnel, and that is not set up: the team has no Africa's Talking account, so `scripts/ussd.sh` posts the same form fields to the API on the laptop. A dashed border or a dotted arrow means planned, not running yet.

**Covers:** CON02, CON07, NFR01.

```mermaid
flowchart LR
    subgraph laptop ["Developer laptop (macOS or WSL)"]
        subgraph docker ["Docker: backend/compose.yaml"]
            pg[("<b>PostgreSQL 16</b><br/>published on localhost:5432")]
        end
        api["<b>API</b><br/>uvicorn app.main:app<br/>port 8000"]
        worker["<b>Outbox worker</b><br/>python -m app.worker"]
        vite["<b>Vite dev server</b><br/>port 5173: /staff and /join,<br/>passes /api on to port 8000"]
        browser["<b>Browser</b><br/>staff board and patient page"]
        ussdsh["<b>scripts/ussd.sh</b><br/>plays one USSD screen,<br/>as Africa's Talking would"]
        agent["<b>ngrok agent</b><br/>[not set up: no<br/>Africa's Talking account]"]
    end

    ngrok["<b>ngrok</b><br/>[outside service, free plan]<br/>one fixed dev domain"]
    at["<b>Africa's Talking sandbox</b><br/>[outside service, no account yet]<br/>USSD simulator"]
    nalo["<b>Nalo</b><br/>[outside service]<br/>SMS gateway"]

    browser -- "1. Pages and API calls<br/>[HTTP, localhost]" --> vite
    vite -- "2. /api requests<br/>[HTTP, localhost]" --> api
    api -- "3. SQL<br/>[localhost:5432]" --> pg
    worker -- "4. SQL" --> pg
    at -. "5. USSD callbacks<br/>[HTTPS POST to the dev domain]" .-> ngrok
    ngrok -. "6. Through the tunnel<br/>[the agent's outbound connection]" .-> agent
    agent -. "7. [HTTP, localhost:8000]" .-> api
    worker -- "8. Send SMS<br/>[HTTPS POST, JSON, outbound]" --> nalo
    ussdsh -- "9. The same form fields<br/>[HTTP POST, localhost:8000]" --> api

    classDef running fill:#438dd5,stroke:#2e6295,color:#ffffff
    classDef planned fill:#438dd5,stroke:#9cc3ea,color:#ffffff,stroke-dasharray:5 4
    classDef external fill:#6b6b6b,stroke:#4d4d4d,color:#ffffff
    class pg,api,worker,vite,browser,ussdsh running
    class agent planned
    class ngrok,at,nalo external
    style laptop fill:none,stroke:#1168bd,stroke-width:2px
    style docker fill:none,stroke:#6b6b6b,stroke-dasharray:6 4
```

### Key for Figure DP-1

- **`scripts/demo.sh` starts arrows 1 to 4 and 8 in one command:** the database, the migrations, a seeded staff user, the API, the outbox worker and the Vite server. It reads `backend/.env`, which git ignores and which holds the Nalo key. Without the key the worker still queues texts, and every send fails.
- **Arrow 9 stands in for arrows 5 to 7.** `scripts/ussd.sh` (PR #109) posts the fields Africa's Talking would send, to the same route, `/gateway/{secret}/ussd`. That is how the Milestone 2 demo shows USSD.
- **Arrows 5 to 7 are planned.** If the team opens an Africa's Talking account, the USSD callback comes through the tunnel. ngrok's free plan allows 20,000 requests a month, and the board polls every 15 s, so the board and the patient page stay on localhost. On the demo VM (DP-2) the callback needs no tunnel.
- **Arrow 8 goes out only.** We call Nalo, and Nalo never calls us, because delivery reports are not built. So texts work from a laptop with no tunnel. They are real texts to real phones.
- **CI** (GitHub Actions) is not drawn: it runs the tests against its own PostgreSQL 16, but it serves nobody. CI has no Nalo key, and the tests replace Nalo with a fake, so CI never sends a text.

## Figure DP-2: the demo host, planned

**Figure DP-2:** for the demo, one virtual machine runs everything in Docker Compose: Caddy, the API, the outbox worker and PostgreSQL 16. **Planned, not built:** it is built in [#113](https://github.com/ASU-MICS-2028/se-company-a-capstone/issues/113). The hosting decision chose Oracle Cloud's Always Free VM, with Azure for Students as the fallback if nobody opened an Oracle account by 30 Nov. Nobody did, so the fallback applies: an Azure for Students VM running the same Compose file. Its size and set-up are #113's to choose. Dark blue boxes are the users' devices, grey is outside our control, and a dashed border or a dotted arrow means planned.

**Covers:** CON07, NFR01, NFR06, NFR07, NFR11, SEC08, SEC10.

```mermaid
flowchart LR
    phone["<b>Patient's phone</b><br/>basic or smartphone"]
    at["<b>Africa's Talking sandbox</b><br/>[outside service, no account yet]<br/>USSD"]
    nalo["<b>Nalo</b><br/>[outside service]<br/>SMS"]
    clinic["<b>Clinic laptop</b><br/>browser: staff board (PWA),<br/>local copy in IndexedDB"]

    subgraph vm ["One VM, Azure for Students [planned in issue 113]. Firewall opens only 22, 80 and 443"]
        subgraph compose ["Docker Compose, one network"]
            caddy["<b>Caddy</b><br/>ports 80 and 443, Let's Encrypt<br/>certificate for the VM's IP.<br/>Serves the built board and page"]
            api["<b>API</b><br/>uvicorn, FastAPI, Python 3.12"]
            worker["<b>Outbox worker</b><br/>python -m app.worker"]
            pg[("<b>PostgreSQL 16</b><br/>no published port,<br/>data on a volume")]
        end
    end

    phone -. "1. USSD<br/>[mobile network]" .-> at
    phone -- "2. Patient web page<br/>[HTTPS]" --> caddy
    clinic -- "3. Staff board and its API calls<br/>[HTTPS]" --> caddy
    at -. "4. USSD callbacks<br/>[HTTPS POST, secret in the path]" .-> caddy
    caddy -- "5. API requests<br/>[HTTP, Compose network]" --> api
    api -- "6. SQL [Compose network]" --> pg
    worker -- "7. SQL [Compose network]" --> pg
    worker -- "8. Send SMS<br/>[HTTPS POST, JSON, outbound]" --> nalo
    nalo -- "9. Come now SMS<br/>[mobile network]" --> phone

    classDef planned fill:#438dd5,stroke:#9cc3ea,color:#ffffff,stroke-dasharray:5 4
    classDef external fill:#6b6b6b,stroke:#4d4d4d,color:#ffffff
    classDef person fill:#08427b,stroke:#052e56,color:#ffffff
    class caddy,api,worker,pg planned
    class at,nalo external
    class phone,clinic person
    style vm fill:none,stroke:#1168bd,stroke-width:2px,stroke-dasharray:6 4
    style compose fill:none,stroke:#6b6b6b,stroke-dasharray:6 4
```

### Key for Figure DP-2

| Box | Why it is there | From the hosting decision |
|---|---|---|
| **The VM** | Always on: a USSD reply must arrive within 10 s, and a free platform that sleeps takes about a minute to wake | The fallback: "a small Linux VM paid from the $100 student credit, running the same Compose file". The first choice, Oracle's Always Free Arm VM, was not used, because nobody opened an Oracle account by 30 Nov |
| **Caddy** | The only process facing the internet. It gets and renews the HTTPS certificate itself, and serves the built staff board and patient page as files | Let's Encrypt six-day certificates for an IP address, renewed without a person |
| **API** | The queue rules, the USSD menu and the predictor, in one process | The API, the worker and PostgreSQL run on one machine, from one Compose file |
| **Outbox worker** | Sends the texts through Nalo, as a separate process from the same code, so a hung SMS call can't freeze the API | Two processes, the reason a free tier with no worker was rejected |
| **PostgreSQL 16** | Everything that must survive a restart. Reachable only on the Compose network, never from the internet (SEC10) | No hosted database while the VM runs PostgreSQL |

- **Arrows 1 and 4 are dotted** because they need an Africa's Talking account, which is an optional box in #113. Without it, USSD is shown with `scripts/ussd.sh`, as in DP-1.
- **Texts go out only** (arrow 8). Nalo needs no address on the VM. Its key lives in the VM's own settings, never in the repo or the built JavaScript.
- **What the clinic needs:** a browser and the internet. When the internet drops, the board keeps working from its local copy and replays later (Figure [SD-4](sequences.md#figure-sd-4-the-offline-board-replays-its-taps-on-reconnect)).
- **Availability is measured here**, against `/health` on this VM, not on a laptop (NFR07, NFR11). `/health` tells "up" (200) from "database down" (503).
- **Keep the staff token out of the public build.** Vite copies every `VITE_` setting into the JavaScript that it builds, and Caddy serves that one build to patients as well as staff. Until staff login exists (#91), the demo build must not set `VITE_STAFF_TOKEN`; the board can read the token from its own browser storage instead (`twen-staff-token`).
- **If the VM is too small for PostgreSQL,** the hosting decision says to use Supabase's free database as a plain PostgreSQL server only.
