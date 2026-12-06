---
issue: 85
title: "Diagrams for the docs package: use case, sequence, activity, state and deployment"
workstream: architecture
owner: Eric Sunu
status: done
milestone: M2 Core demo
depends_on: "#5"
---

# Diagrams for the docs package: use case, sequence, activity, state and deployment

Issue: [#85](https://github.com/ASU-MICS-2028/se-company-a-capstone/issues/85). Part of [#7](https://github.com/ASU-MICS-2028/se-company-a-capstone/issues/7). Finishes [#48](https://github.com/ASU-MICS-2028/se-company-a-capstone/issues/48) too.

## Goal

Draw Twɛn from every angle the lecturer asked for (who uses it, in what order, through which states, with which data, on which machines), each tagged with the requirements it shows, so the traceability table and the paper can point at them. Rubric: Architecture and design (5%) and System design (8%).

## Done when

- [x] **Use case diagram:** patient (USSD, SMS, web), nurse, records staff, administrator, and the system actors (Africa's Talking, the predictor). Figures UC-1 and UC-2 in [use-cases.md](../docs/architecture/diagrams/use-cases.md).
- [x] **Sequence diagrams:** join by USSD (SD-1), the "come now" text through the outbox (SD-2), call-next with the clinic-first lock (SD-3), and the offline board's replay (SD-4), in [sequences.md](../docs/architecture/diagrams/sequences.md).
- [x] **Activity diagram:** a patient's visit, including a missed turn, recall, cancel and the midnight close (AD-1, [patient-visit.md](../docs/architecture/diagrams/patient-visit.md)).
- [x] **State diagram:** the ticket's statuses from the contract (ST-1), plus the text's own states (ST-2), in [ticket-states.md](../docs/architecture/diagrams/ticket-states.md). It uses the contract's names (`seen`, `no_show`), not this issue's older `done` and `missed`, and says so.
- [x] **Component interaction and data flow:** what crosses each boundary, and where phone numbers live and for how long (DF-1, [data-flow.md](../docs/architecture/diagrams/data-flow.md)).
- [x] **Deployment diagram:** development with the ngrok tunnel (DP-1), and the planned Oracle demo host with Caddy, the API, the worker and PostgreSQL (DP-2), in [deployment.md](../docs/architecture/diagrams/deployment.md).
- [x] C4 levels 1 to 3 finished (#48): level 3 and the deployment assumptions added to [c4.md](../docs/architecture/c4.md).
- [x] All listed in [docs/architecture/diagrams/](../docs/architecture/diagrams/README.md), each with a **Covers:** line of requirement IDs, and a table from requirement to figure. C4 stays in `c4.md`, linked from the list.

## Inputs and outputs

- **Uses:** the requirements matrix (#5), contract v0.2.1, the data model, the decisions of 24 Nov to 3 Dec, and the code on `main` (`backend/app/`, `frontend/src/offline/`).
- **Produces:** `docs/architecture/diagrams/*.md` and the updated `docs/architecture/c4.md`, for the paper (#13), the ASERC talk (#16) and the traceability matrix's Diagram column (#5).

## Steps

1. Read the code and the decisions, so each figure draws what is built and marks what is only designed.
2. Draw each figure in Mermaid, with numbered steps or arrows and a short key.
3. Tag each figure with the requirement IDs it shows, check every ID exists in the matrix, and build the requirement-to-figure table from the tags.
4. Render every block with the Mermaid CLI, and check every relative link and anchor resolves.

## Out of scope

- Editing the traceability matrix (Liza's file): the table in `diagrams/README.md` is there for her to point at.
- Changing the contract or the data model where a figure found a gap: those are listed in the PR for their owners.
- Class and ER diagrams: the ERD is in the data model (#47).

## Log

- 2026-12-06: All figures drawn and render-checked; PR opened for review.
