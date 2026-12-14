---
issue: 8
title: Backend: API and database built to the contract
workstream: backend
owner: Eric Sunu
status: in-progress
milestone: M2 Core demo
depends_on: #7
---

# Backend: API and database built to the contract

Issue: [#8](https://github.com/ASU-MICS-2028/se-company-a-capstone/issues/8)

## Goal

Implement the API from the contract. Rubric: Functionality (10%), Code Quality (5%).

## Done when

- [ ] Every endpoint in `openapi.yaml` implemented and returning the documented shapes. *10 Dec:* comparing `app.openapi()` with the contract, 18 of its 20 operations are served. Not built: `POST /gateway/{secret}/sms-delivery` (the SMS provider is Nalo, whose reports differ, #110) and `PUT /clinics/{clinicId}/status` (#54, a Should, moved to M3).
- [x] Database migrations. Alembic `0001` to `0004` in `backend/migrations/versions/` (baseline, queue tables, offline board, SMS outbox).
- [x] Calls the intelligent component through its interface, with a stub until #9 is ready. `predict()` in `backend/app/predictor.py`: naive (the default) and M/M/c adapters, and a learned-model stub that falls back to naive until #9 ships the model file.
- [x] Unit tests run in CI. `.github/workflows/code.yml` runs ruff and pytest on `backend/` against PostgreSQL 16 (230 passed on the merge of #110).
- [x] Build and run instructions in the README. [backend/README.md](../backend/README.md): "Run it", "Test it", and the worker under "Come now" texts.

## Inputs and outputs

- **Uses:** `docs/architecture/openapi.yaml`
- **Produces:** `backend/` (folder confirmed in #7)

## Steps

1. Scaffold and health endpoint
2. Endpoints, one PR each
3. Stub the model interface
4. Tests

## Out of scope

- UI

## Log

- 2026-11-14: Plan created with the repository setup.
