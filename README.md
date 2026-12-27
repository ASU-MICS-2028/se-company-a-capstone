<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="docs/brand/logo-reversed.svg">
    <img src="docs/brand/logo.svg" alt="Nyansapo Systems logo: the Adinkra wisdom knot in maroon with a gold centre, and the word Nyansapo" width="380">
  </picture>
</p>

<h1 align="center">Does an offline staff board keep a clinic queue correct when the network fails?</h1>

<p align="center">
  <b>Twɛn</b> ("wait" in Twi): a virtual queue for Ghanaian outpatient departments that keeps working when the internet doesn't.<br>
  Nyansapo Systems · ICS530 Software Engineering Essentials · Ashesi University · December 2026
</p>

<p align="center">
  <img alt="Product: Twɛn" src="https://img.shields.io/badge/product-Tw%C9%9Bn-8a1c2b?style=flat-square">
  <img alt="ASERC 17 Dec 2026" src="https://img.shields.io/badge/ASERC-17_Dec_2026-e0a21b?style=flat-square">
  <img alt="FastAPI" src="https://img.shields.io/badge/API-FastAPI-22181a?style=flat-square">
  <img alt="React + TypeScript + Vite" src="https://img.shields.io/badge/frontend-React_%2B_TS_%2B_Vite-22181a?style=flat-square">
  <img alt="PostgreSQL" src="https://img.shields.io/badge/db-PostgreSQL-22181a?style=flat-square">
</p>

<p align="center">
  <a href="#the-artefact">Live demo</a> ·
  <a href="#reproduce-it">Reproduce it</a> ·
  <a href="#how-the-pieces-fit-together">How it fits together</a> ·
  <a href="#the-team">The team</a> ·
  <a href="paper/main.pdf">The paper</a>
</p>

---

## The problem

Patients at Ghanaian outpatient departments (OPDs) wait for hours. At Korle-Bu Teaching Hospital, 56.4% of 274 sampled outpatients said they waited 120 minutes or more ([ethics notes, section 2](docs/ethics/README.md)). Each morning the patient decides when to leave home, and the nurse at the desk decides who is called next. Twɛn gives the patient a ticket from any phone (USSD on `*920*260#`, or the web), a predicted wait, and one "come now" text when their turn is near. It gives the nurse a staff board that keeps working through a network cut and sends every tap once the link is back. **Our research question is whether that offline board really keeps the queue correct when the network fails.**

**Status:** final submission for Milestone 3. We presented at the Ashesi Software Engineering Research Conference (ASERC) on 17 Dec 2026 and submitted on 18 Dec. The paper is in [`paper/`](paper/main.pdf). Since 19 Dec the live copy runs on the class Coolify ([deploy/README.md](deploy/README.md#on-the-class-coolify)): <https://se-a-twen.asumics.online>.

## How it works

<p align="center">
  <img src="docs/media/twen-story.gif" width="820" alt="Animated illustration in six steps. Ama dials *920*260# to join the queue, gets ticket B-015 with a wait of about 30 to 60 minutes, waits at home while the clock ticks and the queue moves, receives a Come now text, is checked in by the nurse, and is seen by the doctor. The ticket and times are made-up examples.">
</p>

<p align="center">
  <img src="docs/media/ussd-join.gif" width="820" alt="Animation of the USSD screens in six steps. Dial the class's shared code *920*260#. Choose 2, Twɛn, from 0. AutoCare, 1. Smart City, 2. Twɛn. Choose 1, Join the queue. Answer how long it takes to get here, including waiting for transport: 1. Under 15 min, 2. 15-30 min, 3. 30-60 min, 4. Over 1 hour; reply 3. The last screen says: Ticket B-015. 3rd in line. Expected 09:40-10:25. Leave home by 08:40. We will SMS you when to leave. Then one SMS: Twen: come now. Ticket B-015 at Demo District Hospital OPD. Show this text at the desk. The ticket and times are an example.">
</p>

## Why this matters

<p align="center">
  <img src="docs/media/problem.gif" width="820" alt="Animation from our talk: in October 2025 LHIMS, Ghana's hospital records system, was down for almost a week, and Komfo Anokye, Ejisu and Suntreso hospitals went back to exercise books. 56.4% of 274 Korle-Bu outpatients said they waited 120 minutes or more.">
</p>

<p align="center">
  <img src="experiment/analysis/out/fig5-network-timeline.png" width="820" alt="Timeline of our MTN network probe, 11 to 16 December 2026, one row per day. Grey bars show when the probe ran, black blocks show failed checks: early on Sunday 13 December, at about 15:30 and 18:30 on Monday 14 December, at about 21:00 on Tuesday 15 December, and at about 02:00, 06:30 and between 12:30 and 13:40 on Wednesday 16 December. The working day, 08:00 to 16:00, is shaded.">
</p>

Clinics lose their connection. Three of the five staff in our survey reported outages every week ([findings, F11](docs/ux/research/findings.md)), and our own probe on an MTN hotspot caught a 31-minute cut on a Monday afternoon. A board with no offline mode can only say "Not saved: no connection. Do it again when the connection is back." ([results-v3](experiment/results-v3/README.md#online-only-board)).

**The costly mistake is a silent one.** A tap that is lost, or applied twice, can call the wrong patient or skip someone, and nobody knows until the patient complains. A clash that the board shows ("the patient had already cancelled") can be checked with the patient there and then. So we designed the board to put every clash in front of staff, and we tested whether anything slipped through unseen.

## At a glance

| | |
|---|---|
| **Product** | Virtual OPD queue: USSD and web joins, desk tickets for people with no phone, a "come now" text, and an offline-first staff board |
| **Users we designed for** | Patients with button phones or smartphones, and one nurse who does every job (personas in [docs/ux/personas.md](docs/ux/personas.md)) |
| **Architecture** | Modular monolith: one FastAPI app and one PostgreSQL database, with the queue rules in a hexagonal core ([decision](decisions/2026-11-24-architecture-modular-monolith-with-hexagonal-core.md)) |
| **Research question** | Through a network outage, does an offline-first staff board keep a clinic queue correct? Split into RQ1 correctness, RQ2 which rules matter, RQ3 cost ([plan](docs/quality/offline-board-experiment.md)) |
| **Experiment** | Playwright drives the real board, Toxiproxy breaks the link four ways (cut, lost replies, flapping, measured MTN delay), and an oracle compares every tap with the database. Three rounds, 11 to 15 Dec 2026 |
| **Headline result** | All three rounds: **0 of 37,399 taps lost or applied twice** (95% upper bound 8.01 × 10⁻⁵ per tap), and **all 141** expected clashes shown to staff ([RESULTS.md](experiment/analysis/RESULTS.md)) |
| **Against a board with no offline mode** | It lost **1,127 of 1,152** taps in the longest cut ([results-v3](experiment/results-v3/README.md#online-only-board)) |
| **Wait-time model** | On a real call-centre queue, gradient boosting cut mean absolute error from 0.87 to **0.65 minutes** (25%) against a queue-length rule ([intelligence/RESULTS.md](intelligence/RESULTS.md)) |
| **Availability (modelled)** | Staff board 0.966 with no offline mode, **0.9989** with it ([availability](docs/quality/availability-and-reliability.md)) |
| **Real-world check** | 25,253 probe checks over 70.1 hours on MTN: 98.5% answered (95.2% in working-day hours), longest cut 3,022 s. User research with a nurse, a patient and 9 survey responses |


## How the pieces fit together

<p align="center">
  <img src="docs/media/architecture.gif" width="820" alt="Animation from our talk: USSD on any phone, the patient web page and the staff board talk to the API (FastAPI); the API, the outbox worker and PostgreSQL sit inside one dashed box, a modular monolith with a hexagonal core; the worker sends the come now text through the class SMS gateway. A USSD join is saved, the worker writes the text in the same transaction, then sends it: delivered at least once.">
</p>


```mermaid
flowchart LR
    bp["Button phone<br/>dials *920*260#"]
    sp["Smartphone<br/>/join web page"]
    gw["Class's shared<br/>USSD and SMS gateway"]
    board["Staff board PWA<br/>local copy in IndexedDB<br/>one outbox of taps"]
    api["API: FastAPI<br/>queue rules, USSD menu,<br/>predictor port"]
    db[("PostgreSQL<br/>tickets, events,<br/>SMS outbox")]
    worker["Outbox worker<br/>holds texts while<br/>the board is cut off"]
    pred["Predicted wait<br/>learned model served,<br/>naive rule as fallback"]

    bp -- "USSD session" --> gw
    gw -- "signed JSON" --> api
    sp -- "HTTPS" --> api
    board -- "taps with Idempotency-Key<br/>and occurredAt; replayed<br/>after an outage" --> api
    api -- "409 ticket-conflict:<br/>shown to staff" --> board
    api --> db
    api --> pred
    worker -- "reads and marks" --> db
    worker -- "come now text" --> gw
    gw -- "SMS" --> bp

    classDef ours fill:#F8F5F5,stroke:#8A1C2B,stroke-width:2px,color:#22181A
    classDef edge fill:#FFFFFF,stroke:#E6DCDD,stroke-width:1px,color:#22181A
    classDef key fill:#E0A21B,stroke:#22181A,stroke-width:1px,color:#22181A
    classDef store fill:#8A1C2B,stroke:#22181A,color:#FFFFFF
    class api,worker,pred ours
    class bp,sp,gw edge
    class board key
    class db store
```

<p align="center">
  <img src="docs/media/outbox.gif" width="900" alt="Animation from our talk: the staff board comes back online and sends its outbox in order, each tap with a key and occurredAt. Meanwhile B-012 cancelled by USSD in the cloud. The check-in for B-010, the new walk-in B-901 and call this ticket for B-007 are applied; the check-in for B-012 is listed for staff.">
</p>

The board is the gold box. Every staff tap (check in, call, done, missed, recall, move up, desk ticket) goes into one outbox with its own `Idempotency-Key` and the time it happened (`occurredAt`). Online and offline use the same path. After a cut, the board replays "call this ticket" for the patient the nurse actually called, never "call next". The server answers a repeat with the first answer, refuses taps that clash with what happened in the cloud, and the board lists each refusal under "Couldn't apply after the outage". While the front-desk board is quiet for two minutes, or still has taps to send, the worker holds every "come now" text. The rules are in two decisions: [the board](decisions/2026-11-30-offline-staff-board-works-from-a-local-copy-and-replays-on-reconnect.md) and [the server's side](decisions/2026-12-01-offline-replay-backend-rules.md). The C4 views are in [docs/architecture/c4.md](docs/architecture/c4.md).

```mermaid
flowchart LR
    plan["Experiment plan<br/>RQ1 to RQ3, H1 to H5<br/>fixed before the runs"]
    harness["Playwright harness<br/>taps the real board"]
    proxy["Toxiproxy<br/>cut, lost replies,<br/>flapping, measured"]
    stack["Board + API +<br/>PostgreSQL"]
    oracle["Oracle checks (SQL)<br/>taps vs database"]
    csv["summary.csv<br/>per round"]
    analyse["analyse.py<br/>bounds, tests, figures"]
    out["RESULTS.md<br/>and the paper"]

    plan --> harness --> proxy --> stack --> oracle --> csv --> analyse --> out

    classDef step fill:#F8F5F5,stroke:#8A1C2B,stroke-width:2px,color:#22181A
    classDef lead fill:#E0A21B,stroke:#22181A,color:#22181A
    class plan,harness,proxy,stack,oracle,csv,analyse step
    class out lead
```

<p align="center">
  <img src="docs/media/drill.gif" width="900" alt="Animation from our talk: Playwright taps the real board, Toxiproxy breaks the link, the API and PostgreSQL start from a fresh database each pass, and a SQL oracle checks every tap. Four faults: clean cut, lost replies, flapping 20 s on and off, measured MTN. Outages of 5, 25, 100 and 300 taps. H1 to H5 fixed on 11 Dec.">
</p>


Every run is two passes with the same seed: an outage pass and a reference pass with no fault, each starting from 150 waiting tickets on a fresh database. Each round's raw exports and `summary.csv` are committed as they ran ([round 1](experiment/results/README.md), [round 2](experiment/results-v2/README.md), [round 3](experiment/results-v3/README.md)), and `analyse.py` rebuilds every table and figure from them in about 35 seconds. The wait-time numbers come from one deterministic run of `evaluate.py`: two runs on 15 Dec gave identical output ([intelligence/RESULTS.md](intelligence/RESULTS.md)).

## How the team split the work

```mermaid
flowchart LR
    subgraph eric ["Eric Sunu · architecture and backend"]
        e1["#7 #44 API contract,<br/>C4, data model"]
        e2["#8 #50 #53 #59 queue,<br/>USSD menu, web join"]
        e3["#46 #51 predictor port"]
        e4["#113 deploy to one VM"]
    end
    subgraph kobina ["Kobina Opei Jr. · frontend and integration"]
        k1["#10 staff board,<br/>offline outbox, walk-ins"]
        k2["#18 board on the<br/>real backend"]
        k3["#13 experiment harness"]
        k4["#14 ethics and<br/>AI-use draft"]
    end
    subgraph liza ["Liza Aikins · requirements and UX lead"]
        l1["#29 surveys and<br/>competitor review"]
        l2["#5 requirements review"]
        l3["#6 personas, flows,<br/>wireframes, hi-fi design"]
    end
    subgraph henry ["Henry Kofi Brandoh · intelligent component"]
        h1["#9 #144 clinic generator,<br/>naive and M/M/c baselines"]
    end
    subgraph joseph ["Joseph Etse · Scrum Master, quality"]
        j1["#76 backend offline rules,<br/>#52 SMS outbox worker"]
        j2["#13 oracle, MTN probe,<br/>runs and analysis"]
        j3["#9 wait-time model and<br/>real-data check"]
        j4["#11 #12 #15 CI, availability,<br/>Scrum records"]
    end
    subgraph micheal ["Micheal Boadi · paper and talk"]
        m1["#13 paper owner:<br/>checks and rewords"]
        m2["#16 ASERC talk"]
    end

    e1 -- "contract v0.2" --> k1
    e1 -- "contract v0.2.1" --> j1
    l3 -- "wireframes and<br/>hi-fi design" --> k1
    k1 -- "board build" --> k3
    k3 -- "harness" --> j2
    h1 -- "generator and<br/>baselines" --> j3
    e3 -- "predictor port" --> h1
    j2 -- "results" --> m1
    j3 -- "model results" --> m1

    classDef ericC fill:#F8F5F5,stroke:#8A1C2B,stroke-width:2px,color:#22181A
    classDef kobinaC fill:#F8F5F5,stroke:#E0A21B,stroke-width:2px,color:#22181A
    classDef lizaC fill:#F8F5F5,stroke:#22181A,stroke-width:2px,color:#22181A
    classDef henryC fill:#F8F5F5,stroke:#6B5C5F,stroke-width:2px,color:#22181A
    classDef josephC fill:#F8F5F5,stroke:#5C0F1C,stroke-width:3px,color:#22181A
    classDef michealC fill:#F8F5F5,stroke:#6E2814,stroke-width:2px,stroke-dasharray:4 3,color:#22181A
    class e1,e2,e3,e4 ericC
    class k1,k2,k3,k4 kobinaC
    class l1,l2,l3 lizaC
    class h1 henryC
    class j1,j2,j3,j4 josephC
    class m1,m2 michealC
    style eric fill:#FFFFFF,stroke:#8A1C2B
    style kobina fill:#FFFFFF,stroke:#E0A21B
    style liza fill:#FFFFFF,stroke:#22181A
    style henry fill:#FFFFFF,stroke:#6B5C5F
    style joseph fill:#FFFFFF,stroke:#5C0F1C
    style micheal fill:#FFFFFF,stroke:#6E2814
```

<p align="center">
  <img src="docs/media/process.gif" width="820" alt="Animation from our talk: the double diamond. Discover, 18 to 26 Nov: 2 interviews and 9 survey replies. Define, 21 Nov to 3 Dec: 3 personas, a journey map and 16 stories. Develop, 23 Nov to 10 Dec: low-fi, then Figma hi-fi. Deliver, 30 Nov to 17 Dec: built in sprints 3 to 5; 3 user tests, mean SUS 84.">
</p>

On 17 Dec three people tried the live system, two on the web and one over USSD. They finished 8 of 9 tasks without help and gave SUS scores of 80, 97.5 and 75 (mean 84.2), a rough sign with three people. One more person reviewed the colours and layout, and most of the last design changes came from those comments ([results](docs/ux/evaluation/results.md)).

<p align="center">
  <img src="docs/media/burndown.gif" width="820" alt="Animation from our talk: burndown charts, points left each day against the ideal line. Points done: Sprint 2, 21 of 41; Sprint 3, 74 of 83; Sprint 4, 23 of 38; Sprint 5, 34 of 47 by 17 Dec. Sprint 1 had no estimates.">
</p>

Numbers in the boxes are GitHub issues. The Product Owner is the course lecturer, Dr Ebo Adjepon-Yamoah ([decision](decisions/2026-11-23-product-owner-is-the-instructor.md)). Owners were matched on 18 Nov to what each person had already built in public, and three issues nobody clearly fitted were drawn at random ([roles decision](decisions/2026-11-18-roles-and-workstream-owners.md)). Each issue has a plan in [`plans/`](plans/index.md) with its `owner`, and each merged change has a file in [`changes/`](changes/index.md) with its owner and contributors. Handovers are recorded in those files too: the backend offline rules (#76) moved from Eric to Joseph at Sprint 4 planning ([plan 76](plans/76-offline-staff-board-merge-backend.md)), and the Sprint 5 backlog lists the work the Scrum Master took over, with AI help, when the team ran out of time ([sprint 5 backlog](docs/scrum/sprint-5-backlog.md)). We ran four sprints from 16 Nov to 10 Dec and a final one to 18 Dec ([Scrum records](docs/scrum/)).

## The team

<table>
  <tr>
    <td align="center" width="140"><a href="https://github.com/ElikplimSunu"><img src="https://github.com/ElikplimSunu.png?size=120" width="96" alt="Eric Sunu"><br><b>Eric Sunu</b></a><br><sub>Architecture and backend</sub></td>
    <td>Wrote the API contract and froze it at v0.2, drew the C4 views and the data model, and built the backend: the ticket state machine, web join, the USSD menu and the predictor port. Wrote the deploy files and runbook for one cloud VM. <br><sub>Records: <a href="plans/7-architecture-c4-diagrams-data-model-and-api-contract.md">plan 7</a>, <a href="plans/8-backend-api-and-database-built-to-the-contract.md">plan 8</a>, <a href="plans/113-deploy-to-one-cloud-vm.md">plan 113</a>, and his files in <a href="changes/index.md">changes/</a></sub></td>
  </tr>
  <tr>
    <td align="center"><a href="https://github.com/henryhkb"><img src="https://github.com/henryhkb.png?size=120" width="96" alt="Henry Kofi Brandoh"><br><b>Henry Kofi Brandoh</b></a><br><sub>Intelligent component</sub></td>
    <td>Built the first synthetic clinic generator and the naive and M/M/c baselines and their evaluation, which the final wait-time model builds on. Took part in the health-centre interviews, and moved the M/M/c baseline to Erlang B for the first in line (#144). <br><sub>Records: <a href="plans/9-intelligent-component-data-baseline-model-and-evaluation.md">plan 9</a>, <a href="changes/2026-11-28-synthetic-clinic-generator.md">generator</a>, <a href="changes/2026-11-28-naive-and-mmc-baselines.md">baselines</a></sub></td>
  </tr>
  <tr>
    <td align="center"><a href="https://github.com/josetseph"><img src="https://github.com/josetseph.png?size=120" width="96" alt="Joseph Etse"><br><b>Joseph Etse</b></a><br><sub>Scrum Master, quality and CI</sub></td>
    <td>Ran the sprints and wrote the Scrum records, the proposal, CI, the test plan, the risk register, the availability model and the budget. Built the backend offline rules and the SMS outbox worker, wrote the experiment plan, the oracle and the MTN probe, and ran and analysed all three rounds. Rebuilt the wait-time model with the real-data check, built Liza's hi-fi design into the app, and added staff login by role and today's service status. <br><sub>Records: <a href="plans/15-scrum-records-sprint-backlogs-burndown-charts-and-retrospect.md">plan 15</a>, <a href="plans/76-offline-staff-board-merge-backend.md">plan 76</a>, <a href="docs/quality/offline-board-experiment.md">experiment plan</a>, and his files in <a href="changes/index.md">changes/</a></sub></td>
  </tr>
  <tr>
    <td align="center"><a href="https://github.com/AdzeyenaOpei"><img src="https://github.com/AdzeyenaOpei.png?size=120" width="96" alt="Kobina Opei Jr."><br><b>Kobina Opei Jr.</b></a><br><sub>Frontend and integration</sub></td>
    <td>Built the patient page and the staff board, including the offline outbox, opening offline, and offline walk-ins, then wired the board to the real backend. Wrote the experiment harness, drafted the ethics and AI-use notes, and finished the hi-fi look with flat colours and larger tap targets (#143). Took part in the health-centre interviews. <br><sub>Records: <a href="plans/10-frontend-screens-built-against-a-mock-of-the-api-contract.md">plan 10</a>, <a href="plans/18-integration-wire-frontend-backend-and-intelligent-component.md">plan 18</a>, <a href="plans/14-ethics-social-impact-and-ai-use-declaration.md">plan 14</a></sub></td>
  </tr>
  <tr>
    <td align="center"><a href="https://github.com/lnaikins"><img src="https://github.com/lnaikins.png?size=120" width="96" alt="Liza Aikins"><br><b>Liza Aikins</b></a><br><sub>Requirements and UX lead</sub></td>
    <td>Ran the surveys and the competitor review, and closed the user research. Reviewed and took over the requirements. Made the personas, the as-is journey map, the user flows and wireframes, and the hi-fi design in Figma, whose colours this README uses. <br><sub>Records: <a href="plans/5-requirements-functional-non-functional-user-stories-with-acc.md">plan 5</a>, <a href="plans/6-ux-personas-workflows-low-and-high-fidelity-wireframes.md">plan 6</a>, <a href="plans/29-user-research-survey-interviews-observation-and-competitor-review.md">plan 29</a></sub></td>
  </tr>
  <tr>
    <td align="center"><a href="https://github.com/1realMicheal"><img src="https://github.com/1realMicheal.png?size=120" width="96" alt="Micheal Boadi"><br><b>Micheal Boadi</b></a><br><sub>ACM paper and presentation</sub></td>
    <td>Owns the ACM paper: did the literature search behind the research question, and checks and rewords the draft. Owns the ASERC talk and live demo. <br><sub>Records: <a href="plans/13-acm-paper-template-outline-and-related-work.md">plan 13</a>, <a href="plans/16-aserc-talk-and-live-demo.md">plan 16</a>, <a href="changes/2026-12-15-acm-paper-full-draft.md">paper draft</a></sub></td>
  </tr>
</table>

We have no separate contribution statements. Each line above comes from the plans' `owner` fields and the `owner` and `contributors` fields of the files in `changes/`.

## How we know the counts are right

<p align="center">
  <img src="docs/media/rq1-zero.gif" width="820" alt="Animation from our talk: 32,550 staff taps through outages in all three rounds, 0 lost and 0 applied twice. In the same 300-tap clean cut, 5 runs in round 3, an online-only board lost 1,127 of 1,152 taps and our offline board lost 0.">
</p>


We set up the referee before the runs.

- Someone who did not build the board wrote the oracle. Kobina built the board; Joseph wrote the oracle checks as SQL from the API contract ([oracle-checks.sql](docs/quality/oracle-checks.sql)). The harness logs every tap it intends, and after each run the oracle compares that log with the database.
- H1 to H5 and their pass criteria were written into the [experiment plan](docs/quality/offline-board-experiment.md) before the main runs.
- A lost tap has no event and no listed clash. A duplicated tap made two events. A silent difference is a ticket whose final state differs from what the nurse's taps should give, and that the board did not list.
- We found faults in our own referee and wrote them down. In round 1 the plan's measure "differs from the reference pass" counted 1,733 differences, but most came from the script picking patients by their place on screen. After the fix, round 2 counted 24, all in runs where patients cancelled by USSD during the cut. Oracle check 4 overstates the time error of recalled tickets, so we report a per-tap error instead. All of this is in [CAVEATS.md](experiment/analysis/CAVEATS.md).

<p align="center">
  <img src="experiment/analysis/out/fig3-failure-bounds.png" width="620" alt="Failure rate, observed and 95% upper bound, per fault, all three rounds. Lost taps: 0 of 7,332 (cut), 0 of 7,137 (lost replies), 0 of 6,649 (flapping), 0 of 15,615 (measured), 0 of 666 (lost-replies-many), 0 of 37,399 in all. Silent differences: 0 of 4,040, 0 of 3,763, 0 of 3,623, 0 of 9,465, 0 of 442, and 0 of 21,333 tickets in all. Every upper bound is below 1%.">
</p>

The network data comes from a probe that sent one HTTPS request every 10 seconds from a laptop on an MTN phone hotspot to the deployed API ([scripts/network_probe.py](scripts/network_probe.py)). It covers MTN only, mostly nights and a weekend, and a failed name lookup looks the same whether MTN dropped or the laptop's Wi-Fi to the hotspot did.

## Results

### RQ1: is every tap applied once, and is every clash shown?

| Outcome | Failures | Out of | 95% upper bound |
|---|---|---|---|
| Lost taps | 0 | 37,399 taps | 0.000080 |
| Taps applied twice | 0 | 37,399 taps | 0.000080 |
| Silent differences | 0 | 21,333 tickets | 0.000140 |
| Clashes not shown | 0 | 141 clashes | 0.021 |
| Failing runs | 0 | 354 runs | 0.008 |

All three rounds and all four faults, full design, from [RESULTS.md](experiment/analysis/RESULTS.md#rq1-lost-duplicated-silent-differences-conflicts). In round 3's special scenarios (a USSD cancel during the cut, two boards, a skewed clock, an outage across midnight, a reload, two tabs, offline walk-ins, a closed laptop, a call replayed from a second room), 109 of 110 runs passed. The one failure was the test script's fault; after the fix all 30 reruns passed.


### Against a board with no offline mode


| Cell (5 runs each) | Taps | Lost | Told the nurse "not saved" | Tickets left wrong |
|---|---|---|---|---|
| Cut, 300 actions | 1,152 | **1,127** | 1,128 | 732 |
| Flapping, 300 actions | 1,248 | 729 | 710 | 491 |
| Lost replies, 300 actions | 1,144 | 0 | **1,119** | 0 |

From [results-v3, online-only board](experiment/results-v3/README.md#online-only-board). Under lost replies the server saved every tap, but the board told the nurse that 1,119 of them had failed, and she has no way to know which ones to redo. The offline board lost none in the same cells.

### RQ2: which rules matter?

<p align="center">
  <img src="docs/media/rq2-rules.gif" width="820" alt="Animation from our talk: four rules switched off one at a time. A2, replay call next: a second patient called in 5 of 5 runs. A3, no tap time (occurredAt): step times off by up to 13.2 s, p = 0.002. A4, no text hold: texts due and unheld in every 2 s check. A1, no idempotency key: only with A2 off too, 26 and 84 extra calls.">
</p>


| Rule removed | What went wrong | Source |
|---|---|---|
| "Call this ticket" (A2) | A desk replaying a call another room had made also called the second patient, in 5 of 5 runs (0 of 10 with the full design) | [X2](experiment/results-v3/README.md#x2-a-scenario-for-a2) |
| Device time, `occurredAt` (A3) | Stored step times moved: median 8.2 s and largest 13.2 s, against a median of 0.02 s with the full design. Worse in 10 of 10 paired runs (exact Wilcoxon p = 0.002) | [RESULTS.md](experiment/analysis/RESULTS.md#tap-time-error) |
| Text hold (A4) | In every 2-second check during a 2.6-minute outage (395 and 392 checks) the worker had texts due, up to 43 at once | [A4](experiment/results-v3/README.md#a4-text-holds-on-100-action-cells) |
| Idempotency key (A1) | Nothing on its own. With A2 also removed: 26 and 84 extra calls in the 25- and 100-action cells | [A1](experiment/results-v3/README.md#a1-replies-lost-after-the-server-saved-many-requests) |

**Three of the four rules each prevent a failure on their own.** The key is a second line of defence: the other commands are already safe to repeat, so only a replayed "call next" can act twice, and "call this ticket" already removes that.

### RQ3: what does it cost?

<p align="center">
  <img src="experiment/analysis/out/fig1-catch-up.png" width="620" alt="Catch-up time per run against outage size (5, 25, 100 and 300 staff actions), one panel each for rounds 1, 2 and 3 and the measured MTN trace. In rounds 1 to 3 every point is under the 60 s line; the highest are lost-replies runs at 300 actions in round 2, at about 31 and 33 s. In the measured panel the size-100 runs sit at 0 s or between about 20 and 33 s, and one 300-action run is above the line at 91.7 s.">
</p>

In rounds 1 to 3 every full-design run caught up within 60 s of the link returning; the slowest took 33.1 s (round 2, 300 actions, lost replies). Real-time cuts of 5 minutes, 30 minutes and 116.6 minutes lost and doubled nothing, and caught up in 13.0 s at most ([S9](experiment/results-v3/README.md#s9-real-time-outages)). With the laptop closed and taps queued, texts were held 120.01 to 120.36 s after the last good poll and released when the outbox emptied, in all 10 runs (S8).

**H4 (catch-up within 60 s after a measured MTN cut) is supported.** On replays of our MTN probe, all 73 size-100 runs in which the link went down emptied the outbox within 60 s of the link coming back; the slowest took 33.2 s. With 73 runs the exact two-sided 95% interval for that share starts at 0.951, just above the planned 0.95. 72 of those runs replay the probe's 15 failure runs, 3 to 7 times each, at 10 times speed, so this holds for these 15 outages, not for MTN outages in general. At 300 actions, 9 of 10 measured runs caught up within 60 s; one took 91.7 s ([RESULTS.md](experiment/analysis/RESULTS.md#the-measured-cells-and-h4)).

### The wait-time model

<p align="center">
  <img src="docs/media/wait-ranges.gif" width="820" alt="Animation from our talk: mean absolute error in minutes, lower is better. Simulated clinic days: naive 34.19, M/M/c 34.13, gradient boosting 11.76, a 66% gain crossed out. Real call centre (Israel, 1999): naive 0.87, M/M/c 0.70, gradient boosting 0.65, a 25% gain, the figure to quote.">
</p>


| Data | Method | Mean absolute error | Within 15 min (clinic) or 1 min (call centre) | Inside the 80% range |
|---|---|---|---|---|
| Simulated clinic days (23,602 patients) | Naive rule | 34.19 min | 0.378 | n/a |
| | M/M/c | 34.13 min | 0.377 | 0.375 |
| | Gradient boosting, quantile, conformal | **11.76 min** | 0.777 | 0.797 |
| Real call centre (59,879 calls) | Naive rule | 0.87 min | 0.755 | n/a |
| | M/M/c | 0.70 min | 0.764 | 0.627 |
| | Gradient boosting, quantile | **0.65 min** | 0.788 | 0.832 |

From [intelligence/RESULTS.md](intelligence/RESULTS.md) and the [model card](docs/intelligence/model-card.md). No Ghanaian clinic publishes queue data, so we trained on simulated days tuned to published figures (Obuasi sizes; 56.5% waiting 120 minutes or more against Korle-Bu's 56.4%), then checked the same methods on a real bank call centre (Anonymous Bank, Israel, 1999). Since 17 Dec the backend serves the learned model by default, with the naive rule as the fallback if the model fails ([decision](decisions/2026-12-17-serve-the-learned-wait-model-by-default.md)). Its range never starts below about 23 minutes, so a patient next in line is texted whatever their travel time ([decision](decisions/2026-12-17-next-in-line-always-gets-the-come-now-text.md)).

<p align="center">
  <img src="intelligence/figures/fig-accuracy-call-centre.png" width="620" alt="Mean absolute error in minutes on the real call-centre queue: naive 0.87, M/M/c 0.70, GBM point 0.71, GBM quantile 0.65, GBM quantile with conformal 0.65, linear quantile 0.66, linear quantile with conformal 0.66.">
</p>

### What the numbers do not prove

- This was a lab, not a clinic. The nurse was a script on one laptop, the faults came from a proxy, and in the core runs taps came every 250 ms, so a "300-action" outage lasted 103 to 137 s, not a morning.
- The per-tap bounds treat taps as independent, and they are not (taps in one run share a database, a seed and a fault). The per-run bound, 0 failing of 307 runs (upper bound 0.010), is the safer figure.
- We checked that every refused tap appears in the board's list. We did not check that staff understand the list and act on it.
- The 66% gain of the model on simulated days says more about our generator than about the model. On our first, simpler generator, the naive rule given the true consultation time beat it. The 25% gain on real data is the honest figure, and it is on a call centre, not a clinic.

## The real-world check

<p align="center">
  <img src="experiment/analysis/out/fig4-network-by-hour.png" width="620" alt="Our MTN probe, 11 to 16 December 2026, by hour of day: share of failed checks, and median, 90th and 99th percentile round-trip time.">
</p>

| Probe on MTN, 11 to 16 Dec 2026 | Value |
|---|---|
| Checks (one every 10 s) | 25,253 over 70.1 hours, about 12 of them working-day hours |
| Answered | 98.5% over all hours, 95.2% in working-day hours (Mon to Fri, 08:00 to 16:00) |
| Round trip: median, 99th percentile | 189 ms, 883 ms |
| Cuts of 30 s or more | 14 |
| Longest cut | 3,022 s (50 minutes), Tue 15 Dec, 21:04 to 21:54 |
| Longest working-day cut | 1,891 s (31.5 minutes), Mon 14 Dec, 15:29 to 16:00 |

From [RESULTS.md, network profile](experiment/analysis/RESULTS.md#network-profile-mtn-probe-one-check-every-10-s). In working-day hours failure bursts came at 5.83 per 10 hours, against 2.57 over all hours. Most failures were failed name lookups (340 of 344 in the second file), which look the same whether MTN dropped or the laptop's Wi-Fi link to the hotspot did. There is no Telecel trace.


The people side: on 23 Nov we interviewed a nurse and a patient at one community health centre, and three short surveys closed with 9 responses (3 patients, 5 staff, 1 administrator) ([findings](docs/ux/research/findings.md)). That is too few for percentages, so we used it for needs and workflows. Three findings shaped the board: the nurse does every job, so the board must take seconds and add no typing (F5); cuts are weekly, so offline mattered more than our first scope cut assumed (F11); and all five staff respondents had a desktop computer but only two a tablet, so the board is built for a desktop browser first (F14). We have not run Twɛn in a clinic.

## Ethics, inclusion and privacy

A queue ticket shows that someone is seeking care at a named clinic on a named day, and Ghana's Data Protection Act, 2012 (Act 843) treats health data as special personal data. So we treat a ticket as sensitive ([ethics notes](docs/ethics/README.md)).

| Who could be hurt | What we did | What is still weak |
|---|---|---|
| Patients with button phones, or no phone | Everything a smartphone gets also works over USSD and SMS ([decision](decisions/2026-12-03-button-phones-get-everything-smartphones-get.md)). Desk tickets on paper, even offline | Our survey reached smartphone users only. English only; Twi is a future feature ([decision](decisions/2026-12-03-english-only-twi-is-a-future-feature.md)) |
| Patients who joined by phone | One queue for every channel, in issue order (F12) | The model's error grows with phone joiners: 7.6 min with none, 16.6 min with 60% ([intelligence/RESULTS.md](intelligence/RESULTS.md#sensitivity-one-assumption-changed-at-a-time)) |
| Patients told to come too late | Texts are held while the board's queue may be stale | In simulation 8.5% of patients were called before their range started, so a text timed from the low end would reach them late ([model card](docs/intelligence/model-card.md)) |
| Anyone whose number we hold | Phone number only, no name or condition. Masked on screen. Removed 30 days after the visit, not hashed, because a nine-digit number hash can be reversed ([decision](decisions/2026-12-03-remove-phone-numbers-instead-of-hashing-them.md)) | A number typed on the web is not verified ([decision](decisions/2026-11-24-treat-web-phone-numbers-as-unverified.md)) |
| Patients who need care first | No triage: Twɛn predicts time, not health. Staff move someone up only with a reason from a fixed list | A held text keeps patients at home, with no time limit |

**Before and after the offline board**, the modelled availability of the staff board went from 0.966 (about 25 hours down a month) to 0.9989 (49 minutes) ([availability](docs/quality/availability-and-reliability.md)). The experiment used generated phone numbers in a database reset before every pass, the model was trained on simulated days, and the bank call-centre data is downloaded outside the repo and never committed ([data decision](decisions/2026-12-15-check-the-models-on-real-call-centre-data.md)).

## The artefact

<p align="center">
  <img src="docs/media/close.gif" width="820" alt="Animation from our talk: the link between the staff board and the cloud is back, the taps for tickets B-010 to B-015 are kept and sent once, in order, and a come now text goes out.">
</p>


**Live demo:** <https://se-a-twen.asumics.online>. Patients open [`/join`](https://se-a-twen.asumics.online/join). Staff open [`/staff`](https://se-a-twen.asumics.online/staff) and sign in; staff accounts are given out by the team on request. It runs on the class Coolify from `deploy/compose.coolify.yaml`, as set out in [deploy/README.md](deploy/README.md#on-the-class-coolify). The talk and the user tests used a Google Cloud VM at https://34.155.161.246.sslip.io, which was stopped on 19 Dec. Until the class USSD code points at the new toolkit, a real phone on `*920*260#` does not reach this copy, and texts wait for the toolkit admin to switch SMS on ([decision](decisions/2026-12-19-the-live-copy-moves-to-the-class-coolify.md)).

<p float="left" align="center">
  <img src="docs/ux/wireframes/patient-ticket-leave-home-around.png" width="300" alt="Wireframe of the patient ticket page: ticket B-015, 'Leave home around 10:20', based on 30 to 60 minutes of travel, with texts going to a masked number ending 0111.">
  <img src="docs/ux/wireframes/staff-board-offline.png" width="520" alt="Wireframe of the staff board while offline: a dashed notice 'Offline since 09:12. You can keep working: changes are saved on this laptop. 3 changes waiting to send', a 'Couldn't apply after the outage' list with one check-in for a patient who had already cancelled, the queue table with Call next patient and New walk-in, and a Logged today list split into waiting to send and sent.">
</p>

How to read it: the patient's page shows their code, their place in line and when to leave home. On the board, a dashed bar means the laptop is offline and says how many changes are waiting to send. Anything the server refused after a cut sits at the top under "Couldn't apply after the outage", for the nurse to check with the patient. More screens are in [docs/ux/wireframes/](docs/ux/wireframes/); the app itself now uses Liza's hi-fi look.

## The maths

<p align="center">
  <img src="docs/media/availability.gif" width="820" alt="Animation from our talk: the staff board on the demo host, per month. Cloud only: 0.966, 24.8 hours down. With the offline board on a shared laptop: 0.9989, 49 minutes down. If every local cut hits both paths at once: 0.9795.">
</p>


**Availability.** For one part, A = MTBF / (MTBF + MTTR). Parts in series multiply: A = A₁ × A₂ × …. Two paths in parallel give A = 1 − (1 − A₁)(1 − A₂), if they fail independently. The board has two paths, the cloud and its own local copy, but both run on one laptop and a long power cut can take down the router and the laptop together. So the honest answer is a range: **between 0.9795 (cuts fully correlated) and 0.9989** on the demo host, against 0.966 with no offline mode. Inputs, sources and the asserts that check the formulas are in [availability.py](docs/quality/availability.py); the write-up is [availability-and-reliability.md](docs/quality/availability-and-reliability.md).

**Zero failures.** With 0 failures in n trials we report the exact one-sided 95% upper bound, 1 − 0.05^(1/n), next to the rule of three, 3/n. For n = 37,399 taps the exact bound is 8.01 × 10⁻⁵ and the rule of three gives 8.02 × 10⁻⁵. Ablations are compared with the full design pair by pair (same cell, same seed) with an exact Wilcoxon signed-rank test. With 5 pairs per cell the smallest possible two-sided p is 0.0625, so we pool two cells for 10 pairs ([RESULTS.md, RQ2](experiment/analysis/RESULTS.md#rq2-ablations-vs-full-design)).

## Reproduce it

From the repo root. The analysis needs Python 3 and the packages in `experiment/analysis/requirements.txt`.

```bash
# Rebuild every experiment table and figure from the committed results (about 35 s after the install)
python3 -m venv .venv-analysis
.venv-analysis/bin/pip install -r experiment/analysis/requirements.txt
.venv-analysis/bin/python experiment/analysis/analyse.py
# Success: experiment/analysis/out/*.csv, *.md, fig1 to fig5 (.png, .svg) and RESULTS.md are rewritten

# The availability model (under a second; asserts check the formulas before it prints)
python3 docs/quality/availability.py
```

`analyse.py` picks up every `experiment/results*/` folder that has a `summary.csv`, so a rerun now includes round 3. The wait-time results need the call-centre data, downloaded once outside the repo (about 11 MB), and take about 90 s ([intelligence/RESULTS.md](intelligence/RESULTS.md#how-to-reproduce)):

```bash
cd intelligence
.venv/bin/pip install -r requirements.txt pytest ruff
python realdata.py fetch ~/twen-data/bank
OMP_NUM_THREADS=2 TWEN_BANK_DIR=~/twen-data/bank/ python evaluate.py
python figures.py
```

To run the experiment itself, start Toxiproxy and the API and use the harness in [frontend/e2e/](frontend/e2e/README.md) (`npm run test:experiment`). A full round takes hours: round 3 ran from 00:58 to 10:09 GMT. The repo's own checks, as CI runs them:

```bash
python3 scripts/index.py --check
python3 -m unittest discover -s tests
```

## Run the artefact

Everything on one machine (needs Docker, Python 3.12 and Node 22):

```bash
scripts/demo.sh          # then open http://localhost:5173/staff (board) and /join (patient)
scripts/demo.sh --test   # the same, but runs the integration tests and stops
```

Or the parts on their own. Backend, from `backend/` ([backend/README.md](backend/README.md)):

```bash
python3.12 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt ruff pytest
docker compose up -d --wait
alembic upgrade head
uvicorn app.main:app --reload     # http://localhost:8000/health shows {"status":"ok","database":"ok"}
pytest -q
```

Frontend, from `frontend/` ([frontend/README.md](frontend/README.md)); without `VITE_API_BASE_URL` it runs on the mock API:

```bash
npm ci
npm run dev     # usually http://localhost:5173
npm test        # Vitest unit tests
```

Deploy or redeploy on a VM ([deploy/README.md](deploy/README.md)): copy `deploy/.env.example` to `deploy/.env`, set `TWEN_DOMAIN=<your domain>`, `POSTGRES_PASSWORD=<secret>` and `TWEN_GATEWAY_SECRET=<secret>`, then:

```bash
cd ~/twen/deploy
docker compose up -d --build                 # first build takes several minutes on one vCPU
curl https://<your domain>/api/health        # {"status":"ok","database":"ok"}
docker compose exec api python -m app.seed accounts demo-opd "Demo District Hospital OPD" B
# after a merge: cd ~/twen && git pull && cd deploy && docker compose up -d --build
```

The seed makes one login account per role (`nurse`, `records`, `admin`) and prints a made-up password for each, once. Staff open `https://<your domain>/staff` and sign in. Never paste `.env`, a password or any value from them into an issue, a chat or a slide.

## Where things are

| Path | What it holds |
|---|---|
| [`backend/`](backend/README.md) | FastAPI app, queue rules, USSD menu, SMS worker, predictor port, tests |
| [`frontend/`](frontend/README.md) | Patient page and staff board (React, TypeScript, Vite), offline outbox; [`frontend/e2e/`](frontend/e2e/README.md) is the experiment harness |
| [`deploy/`](deploy/README.md) | Docker Compose, Caddy, and the runbooks for one VM and for the class Coolify |
| [`experiment/`](experiment/analysis/RESULTS.md) | Raw results of rounds 1 to 3, the analysis script, its tables and figures, and the caveats |
| [`intelligence/`](intelligence/README.md) | Clinic generator, baselines, the wait-time model, its results and figures |
| [`paper/`](paper/main.pdf) | The ACM paper (`main.tex`, `main.pdf`) and its claim checklist |
| [`docs/architecture/`](docs/architecture/c4.md) | C4 views, data model, OpenAPI contract, sequence and state diagrams |
| [`docs/quality/`](docs/quality/test-plan.md) | Test plan, risk register, availability model, budget, experiment plan, oracle checks |
| [`docs/ux/`](docs/ux/personas.md) | Research, personas, journey map, user flows, wireframes |
| [`docs/requirements/`](docs/requirements/requirements-matrix.md) | Requirements matrix, user stories, traceability |
| [`docs/ethics/`](docs/ethics/README.md) | Ethics notes and the AI-use log compiled from `changes/` |
| [`docs/scrum/`](docs/scrum/) | Sprint backlogs, reviews, retros and burndowns |
| [`plans/`](plans/index.md) · [`changes/`](changes/index.md) · [`decisions/`](decisions/index.md) | One plan per issue, one file per merged change, one file per decision |
| [`knowledge/`](knowledge/index.md) · [`learnings/`](learnings/index.md) | Course notes and lessons from doing, one idea per file |
| [`scripts/`](scripts/) | One-command demo, USSD helper, experiment pieces, network probe, index and AI-log builders |

How we work is in [CONTRIBUTING.md](CONTRIBUTING.md); coding assistants follow [AGENTS.md](AGENTS.md).

## Limits and next steps

- H4 is supported for the 15 MTN outages our probe caught (73 runs), not for MTN outages in general. It needs more working-day cuts and a Telecel trace.
- The cloud's 901st ticket in a day fails with a server error instead of a "full for today" message (found by scenario S7). That needs a fix.
- The clock and midnight scenarios moved only the board's clock. They should be run with the server's clock moved too.
- Only a pilot in a clinic can show whether staff understand the clash list, how long real holds last, and how many hours Twɛn saves a patient. Its event log would also give the clinic queue data the wait-time model needs, so it could be retrained on real clinic days instead of simulated ones.

## AI-use declaration

We used AI throughout, as the course allows, and declared it per change. Every file in [`changes/`](changes/index.md) has `ai_used` and a table of which part, which tool and what the AI did. [`scripts/ai_declaration.py`](scripts/ai_declaration.py) compiles them into [docs/ethics/ai-use-log.md](docs/ethics/ai-use-log.md). Most rows name Claude Code (Anthropic); a few name OpenAI image generation, Gemini, a meeting transcription tool and an unnamed coding assistant. On 14 Dec the lecturer allowed us to draft the paper with AI, provided we check every fact and reword the text ourselves; the paper's own declaration says how.

What stays out: the repo is public, so secrets, student IDs, real phone numbers and personal data never go into it ([AGENTS.md](AGENTS.md), "Never"). There is no real patient data in the project, and the bank call-centre data stays outside the repo. Each change's owner answers for that change, and the team answers for the paper and this README.
