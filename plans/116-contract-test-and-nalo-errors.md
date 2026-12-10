---
issue: 116
title: "Backend: the contract test sees only /health; Nalo errors may keep a phone number"
workstream: backend
owner: Eric Sunu
status: done
milestone: M3 Final and ASERC
depends_on: "#52"
---

# The contract test sees only /health; Nalo errors may keep a phone number

Issue: [#116](https://github.com/ASU-MICS-2028/se-company-a-capstone/issues/116). Part of [#8](https://github.com/ASU-MICS-2028/se-company-a-capstone/issues/8).

## Done when

- [x] The contract test sees every route the routers serve, and fails if it ever sees none of them again. `api_routes()` in `backend/tests/test_contract.py` walks into the wrapped routers; a second assertion compares with `app.openapi()`.
- [x] Long runs of digits in Nalo's error text are replaced before they reach `last_error` or the log, with a test. `scrub()` in `backend/app/sms.py`; `test_an_error_that_echoes_the_number_does_not_keep_it`.
