---
title: The USSD menu answers the class's shared code, *920*260#
date: 2026-12-11
owner: Joseph Etse
contributors: none
issue: "#120"
pr: "#123"
ai_used: yes
---

# The USSD menu answers the class's shared code, *920*260#

## What changed

- `backend/app/ussd_api.py`: a second route, `POST /ussd/shared`, for the shared gateway's signed JSON. It checks the HMAC-SHA256 signature and its timestamp (401 otherwise), turns `path` into the old `text`, and answers with the same screens as `{"message", "end"}`. Simulator sessions see the menus but never join or cancel.
- `docs/architecture/openapi.yaml`: contract v0.2.4 lists the route.
- `decisions/2026-12-11-answer-the-shared-ussd-code-in-its-own-signed-format.md`: why this format, and why the simulator saves nothing (proposed, for Eric).
- `backend/tests/test_shared_ussd.py`: 16 tests. `backend/README.md`: how to register and test.

## Why

No team has an Africa's Talking account, so no real phone has reached the menu. Another group's live Nalo code forwards sessions to each team's endpoint. Its simulator lets anyone type any phone number, and without the simulator rule a join there would make our worker text that number.

## How to check it

From `backend/`, with `DATABASE_URL` set: `pytest -q tests/test_shared_ussd.py` (16 passed), `pytest -q` (250 passed), `ruff check .`. With the simulator rule removed, 2 tests fail; with the timestamp check removed, 2 fail.

## AI use

| Part | Tool | What the AI did |
|---|---|---|
| Route, tests, contract entry, decision, README | Claude Code | Wrote them from the gateway's published docs and the existing USSD route, and ran the tests |
