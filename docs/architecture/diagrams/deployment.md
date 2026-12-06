# Deployment diagrams: where each part runs, in development and for the demo

**Status:** draft for [#85](https://github.com/ASU-MICS-2028/se-company-a-capstone/issues/85) and [#48](https://github.com/ASU-MICS-2028/se-company-a-capstone/issues/48), part of [#7](https://github.com/ASU-MICS-2028/se-company-a-capstone/issues/7). See the [diagram list](README.md) for the other figures and the key to "built" and "designed". The assumptions behind these figures, and what happens when a part is down, are in [c4.md, Deployment assumptions](../c4.md#deployment-assumptions).

A deployment diagram shows the machines and the processes running on each, and the network links between them. The C4 container view says *what* runs; this says *where*. It follows the [hosting decision](../../../decisions/2026-11-24-dev-tunnel-and-an-always-on-free-demo-host.md) (proposed): develop on a laptop with an ngrok tunnel for Africa's Talking's callbacks, and demo on one always-on free virtual machine.

## Figure DP-1: development, today

**Figure DP-1:** one developer's laptop runs the whole system. Only Africa's Talking's callbacks need a public address, so only they go through the ngrok tunnel. A dashed border means designed or planned, not running yet.

**Covers:** CON02, CON07, NFR01.

```mermaid
flowchart LR
    subgraph laptop ["Developer laptop (macOS or WSL)"]
        subgraph docker ["Docker: backend/compose.yaml"]
            pg[("<b>PostgreSQL 16</b><br/>published on localhost:5432")]
        end
        api["<b>API</b><br/>uvicorn app.main:app<br/>port 8000"]
        worker["<b>Outbox worker</b><br/>python -m app.worker<br/>[designed, issue 52]"]
        vite["<b>Vite dev server</b><br/>port 5173: /staff and /join,<br/>passes /api on to port 8000"]
        browser["<b>Browser</b><br/>staff board and patient page"]
        agent["<b>ngrok agent</b><br/>[planned with issue 53]"]
    end

    ngrok["<b>ngrok</b><br/>[outside service, free plan]<br/>one fixed dev domain"]
    at["<b>Africa's Talking sandbox</b><br/>[outside service]<br/>USSD and SMS simulator"]

    browser -- "1. Pages and API calls<br/>[HTTP, localhost]" --> vite
    vite -- "2. /api requests<br/>[HTTP, localhost]" --> api
    api -- "3. SQL<br/>[localhost:5432]" --> pg
    worker -. "4. SQL" .-> pg
    at -. "5. USSD and delivery report callbacks<br/>[HTTPS POST to the dev domain]" .-> ngrok
    ngrok -. "6. Through the tunnel<br/>[the agent's outbound connection]" .-> agent
    agent -. "7. [HTTP, localhost:8000]" .-> api
    worker -. "8. Send SMS<br/>[HTTPS, sandbox API]" .-> at

    classDef running fill:#438dd5,stroke:#2e6295,color:#ffffff
    classDef planned fill:#438dd5,stroke:#9cc3ea,color:#ffffff,stroke-dasharray:5 4
    classDef external fill:#6b6b6b,stroke:#4d4d4d,color:#ffffff
    class pg,api,vite,browser running
    class worker,agent planned
    class ngrok,at external
    style laptop fill:none,stroke:#1168bd,stroke-width:2px
    style docker fill:none,stroke:#6b6b6b,stroke-dasharray:6 4
```

### Key for Figure DP-1

- **`scripts/demo.sh` starts arrows 1 to 3 in one command:** the database, the migrations, a seeded staff user, the API and the Vite server.
- **Why only the callbacks use the tunnel** (arrows 5 to 7): ngrok's free plan allows 20,000 requests a month, and the board polls every 15 s. The board and the patient page stay on localhost.
- **Why a tunnel at all:** Africa's Talking calls us, so even development needs an address on the internet. The tunnel is set up with the USSD work (#53); until then nothing uses it.
- **CI** (GitHub Actions) is not drawn: it runs the tests against its own PostgreSQL 16, but it serves nobody.

## Figure DP-2: the demo host, planned

**Figure DP-2:** for the demo, one Oracle Cloud Always Free virtual machine runs everything in Docker Compose: Caddy, the API, the outbox worker and PostgreSQL 16. **Planned, not built:** nobody has signed up for Oracle yet, and the demo's Compose file with Caddy is not written (`backend/compose.yaml` runs only the development database). If Oracle refuses the sign-up, the same Compose file runs on an Azure for Students VM. Dark blue boxes are the users' devices, grey is outside our control, and a dashed border means planned.

**Covers:** CON07, NFR01, NFR06, NFR07, NFR11, SEC08, SEC10.

```mermaid
flowchart LR
    phone["<b>Patient's phone</b><br/>basic or smartphone"]
    at["<b>Africa's Talking sandbox</b><br/>[outside service]"]
    clinic["<b>Clinic laptop</b><br/>browser: staff board (PWA),<br/>local copy in IndexedDB"]

    subgraph vm ["Oracle Cloud Always Free VM [planned]: Arm, VM.Standard.A1.Flex. Firewall opens only 22, 80 and 443"]
        subgraph compose ["Docker Compose, one network"]
            caddy["<b>Caddy</b><br/>ports 80 and 443, Let's Encrypt<br/>certificate for the VM's IP.<br/>Serves the built board and page"]
            api["<b>API</b><br/>uvicorn, FastAPI, Python 3.12"]
            worker["<b>Outbox worker</b><br/>python -m app.worker"]
            pg[("<b>PostgreSQL 16</b><br/>no published port,<br/>data on a volume")]
        end
    end

    phone -- "1. USSD and SMS<br/>[mobile network]" --> at
    phone -- "2. Patient web page<br/>[HTTPS]" --> caddy
    clinic -- "3. Staff board and its API calls<br/>[HTTPS]" --> caddy
    at -- "4. USSD and delivery report callbacks<br/>[HTTPS POST, secret in the path]" --> caddy
    caddy -- "5. API requests<br/>[HTTP, Compose network]" --> api
    api -- "6. SQL [Compose network]" --> pg
    worker -- "7. SQL [Compose network]" --> pg
    worker -- "8. Send SMS<br/>[HTTPS, outbound]" --> at

    classDef planned fill:#438dd5,stroke:#9cc3ea,color:#ffffff,stroke-dasharray:5 4
    classDef external fill:#6b6b6b,stroke:#4d4d4d,color:#ffffff
    classDef person fill:#08427b,stroke:#052e56,color:#ffffff
    class caddy,api,worker,pg planned
    class at external
    class phone,clinic person
    style vm fill:none,stroke:#1168bd,stroke-width:2px,stroke-dasharray:6 4
    style compose fill:none,stroke:#6b6b6b,stroke-dasharray:6 4
```

### Key for Figure DP-2

| Box | Why it is there | From the hosting decision |
|---|---|---|
| **The VM** | Always on: a USSD reply must arrive within 10 s, and a free platform that sleeps takes about a minute to wake. The Always Free allowance has no end date | Oracle `VM.Standard.A1.Flex`, sized small (for example 1 OCPU and 4 GB) so memory stays above Oracle's 20% idle rule |
| **Caddy** | The only process facing the internet. It gets and renews the HTTPS certificate itself, and serves the built staff board and patient page as files | Let's Encrypt six-day certificates for an IP address, renewed without a person |
| **API** | The queue rules, the USSD menu, the delivery reports and the predictor, in one process | The Arm shape needs an `arm64` build of every image |
| **Outbox worker** | Sends the texts, as a separate process from the same code, so a hung SMS call can't freeze the API | Two processes, the reason a free tier with no worker was rejected |
| **PostgreSQL 16** | Everything that must survive a restart. Reachable only on the Compose network, never from the internet (SEC10) | No hosted database while the VM runs PostgreSQL |

- **What the clinic needs:** a browser and the internet. When the internet drops, the board keeps working from its local copy and replays later (Figure [SD-4](sequences.md#figure-sd-4-the-offline-board-replays-its-taps-on-reconnect)).
- **Availability is measured here**, against `/health` on this VM, not on a laptop (NFR07, NFR11). `/health` tells "up" (200) from "database down" (503).
- **Keep the staff token out of the public build.** Vite copies every `VITE_` setting into the JavaScript that it builds, and Caddy serves that one build to patients as well as staff. Until staff login exists (#91), the demo build must not set `VITE_STAFF_TOKEN`; the board can read the token from its own browser storage instead (`twen-staff-token`).
- **Fallback:** an Azure for Students VM with the same Compose file, paid from the student credit, needing no card. If the VM is too small for PostgreSQL, Supabase's free database is used as a plain PostgreSQL server only.
