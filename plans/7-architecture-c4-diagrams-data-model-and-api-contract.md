---
issue: 7
title: Architecture: C4 diagrams, data model and API contract
workstream: architecture
owner: Eric Sunu
status: done
milestone: M2 Core demo
depends_on: #1
---

# Architecture: C4 diagrams, data model and API contract

Issue: [#7](https://github.com/ASU-MICS-2028/se-company-a-capstone/issues/7)

## Goal

Fix the system's shape and the API contract early, so backend, frontend and the intelligent component can be built in parallel against it. Rubric: System Design (8%), Architecture and Design (5%).

## Done when

- [x] C4 level 1 and 2 diagrams (plus level 3 for the core service). [c4.md](../docs/architecture/c4.md): levels 1 to 3, brought up to date with the SMS worker in #112.
- [x] Data model / schema. [data-model.md](../docs/architecture/data-model.md): nine tables, the ERD and a check script (41 checks); the migrations follow it.
- [x] API contract as `docs/architecture/openapi.yaml`, with example payloads. [openapi.yaml](../docs/architecture/openapi.yaml), v0.2.3, with examples on its requests and responses; Redocly: valid.
- [x] Interface for the intelligent component (input, output, latency budget). [predictor-interface.md](../docs/architecture/predictor-interface.md): inputs, output and a budget of under 50 ms at the 95th percentile.
- [x] Tech stack and programming-model rationale in `decisions/`. [Backend stack](../decisions/2026-11-24-backend-stack-sync-fastapi-and-postgres.md) and [architecture style](../decisions/2026-11-24-architecture-modular-monolith-with-hexagonal-core.md), both still `proposed`.
- [x] Deployment assumptions. [c4.md, Deployment assumptions](../docs/architecture/c4.md#deployment-assumptions), with the failure table and the figures [DP-1 and DP-2](../docs/architecture/diagrams/deployment.md). The demo host itself is #113.

## Inputs and outputs

- **Uses:** #1, #5 (draft is enough)
- **Produces:** `docs/architecture/`; `decisions/` for the stack and style

## Steps

1. Pick the architecture style and record it as a decision
2. Write the contract first and share it the same day. It unblocks #8, #9 and #10
3. Then the diagrams and the schema

## Out of scope

- Implementation

## Log

- 2026-11-14: Plan created with the repository setup.
