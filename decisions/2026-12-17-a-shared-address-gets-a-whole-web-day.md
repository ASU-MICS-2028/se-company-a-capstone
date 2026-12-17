---
title: A shared address can take a whole web day; a per-minute cap stops floods
date: 2026-12-17
status: accepted
deciders: Joseph Etse
issue: "#30"
ai_used: yes
---

# A shared address can take a whole web day; a per-minute cap stops floods

**Accepted on 17 Dec** by Joseph Etse (Scrum Master), for the team: the code and documents on `main` follow it.

## Context

Plan 59 set 60 web joins an hour per client address and named the risk: mobile networks in Ghana put many phones behind one public address, so a busy clinic's patients could be refused for sharing one. The simulated-users run (#174) listed it as issue 7. An Obuasi-sized OPD has about 475 tickets a day across every channel (`intelligence/RESULTS.md`), and the cloud gives at most 300 web tickets a clinic a day (`TWEN_WEB_TICKETS_PER_DAY`). A join is already limited to one ticket per phone per day and 5 joins per phone an hour.

## Decision

The hourly limit per address is 300, as high as a clinic's whole web day, so the address limit never refuses a real clinic before the daily cap does. A second limit, 30 joins per address per minute, stops a script that floods the page. Both are set by environment variables (`TWEN_WEB_JOINS_PER_ADDRESS_PER_HOUR`, `TWEN_WEB_JOINS_PER_ADDRESS_PER_MINUTE`), with the defaults in `backend/app/limits.py`. A retry that carries an Idempotency-Key the server has already answered only reads the stored answer, so it no longer counts against any limit.

## Options we rejected

- **No limit per address:** nothing would slow a script that sends joins for made-up numbers; the per-phone limit does not help when every number is new.
- **Keep 60 an hour and tell clinics to raise it:** the clinics most likely to share one address are the busy ones, and they would find out by refusing patients.

## Consequences

- One address can now make up to 30 joins a minute and 300 an hour. A flood of made-up numbers fills at most the clinic's 300 web tickets for the day before the daily cap stops it; USSD and the desk still work past that cap.
- The load-test commands that raise the hourly limit must now raise the minute limit too (updated in `docs/quality/`, `docs/performance/` and `experiment/simulated-users/README.md`).
