---
issue: 107
title: "Clean-up: remove old phone numbers and old idempotency keys"
workstream: backend
owner: Eric Sunu
status: in-progress
milestone: M3 Final and ASERC
depends_on: "#52"
---

# Clean-up: remove old phone numbers and old idempotency keys

Issue: [#107](https://github.com/ASU-MICS-2028/se-company-a-capstone/issues/107). Part of [#8](https://github.com/ASU-MICS-2028/se-company-a-capstone/issues/8).

## Goal

Keep personal data only as long as we need it. Phone numbers go 30 days after the ticket's day ([decision of 3 Dec](../decisions/2026-12-03-keep-phone-numbers-30-days-then-remove-them.md)). Idempotency keys go after 24 hours, because their request hash covers the phone number of a join and no client repeats a request a day later.

## Done when

- [x] One clean-up step blanks `tickets.phone` on tickets older than the retention period, a setting (`TWEN_PHONE_DAYS`, default 30). Only closed tickets: an active ticket still needs its phone for the text. `clean_up()` in `backend/app/worker.py`.
- [x] The same step deletes `idempotency_keys` rows older than 24 hours.
- [x] It runs in the worker once an hour, and `backend/tests/test_clean_up.py` proves both, including that an active ticket keeps its phone.
- [ ] The data model's open questions 7 and 8 point at it. *In the PR for [#112](https://github.com/ASU-MICS-2028/se-company-a-capstone/issues/112), which is changing `data-model.md` already.*

## How

The worker already runs every 2 seconds as its own process, so the clean-up rides on its loop: at start, then once an hour. Two plain SQL statements in one transaction. The rows they touch are closed and days old, so no request locks them, and the clinic lock is not needed.
