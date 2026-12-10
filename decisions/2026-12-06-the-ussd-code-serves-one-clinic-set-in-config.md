---
title: The USSD code serves one clinic, set in configuration
date: 2026-12-06
status: accepted
deciders: Eric Sunu (backend owner, #8)
issue: "#53"
ai_used: yes
---

# The USSD code serves one clinic, set in configuration

**Accepted on 10 Dec:** Joseph approved the pull request that added it (#105, merged), and the code on `main` follows it: `TWEN_USSD_CLINIC_ID` in `backend/app/ussd_api.py`.

## Context

Every write in the backend belongs to one clinic: the ticket counter, the event log and the clinic-first lock are all per clinic. The board and the web page name their clinic in the path (`/clinics/{clinicId}/...`). The USSD callback does not: Africa's Talking posts `sessionId`, `serviceCode`, `phoneNumber` and `text`, and nothing else.

Neither the contract nor [the data model](../docs/architecture/data-model.md) maps a `serviceCode` to a clinic. The data model lists `serviceCode` as not stored. The [scope cut](2026-11-23-cut-scope-to-fit-milestone-2.md) builds for one clinic, and the demo seeds one, `demo-opd`.

## Decision

The USSD callback serves the clinic named by the environment variable `TWEN_USSD_CLINIC_ID`, which defaults to `demo-opd`. The backend reads it on every call. If it names a clinic that does not exist, the patient gets the apology screen and the log says why.

## Options we rejected

- **A `service_code` column on `clinics`:** a migration and a data model change for a second clinic we don't have. The data model is being edited in another pull request, so it would also risk a conflict before the demo.
- **Take the clinic from the dialled code's last digits:** it ties our ids to the provider's code format, which we don't control.

## Consequences

- One USSD code serves one clinic. A second clinic needs a second deployment, or the mapping column above. That is the change to make if the product grows.
- The demo works with no configuration, because the seeded clinic is `demo-opd`.
- A wrong value fails safely: the patient reads the apology, no ticket is made, and the log names the problem.

## AI use

Claude Code checked the contract and the data model for a mapping, found none, and drafted this decision while building #53. The brief from Eric's session suggested this answer if no mapping existed; Eric has not yet read this file.
