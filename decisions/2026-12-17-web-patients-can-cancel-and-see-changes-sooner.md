---
title: Web patients can cancel their own ticket, and the ticket page refreshes every 10 seconds
date: 2026-12-17
status: accepted
deciders: Joseph Etse (Scrum Master), for Eric Sunu (contract owner, #7) and Kobina Opei Jr. (frontend, #10) to confirm
issue: "#30 (found by the simulated-users run, #174)"
ai_used: yes
---

# Web patients can cancel their own ticket, and the ticket page refreshes every 10 seconds

**Accepted on 17 Dec** by Joseph Etse (Scrum Master), for the team: the code and documents on `main` follow it.

## Context

The simulated-users run (#174) found two gaps on the patient web page. A web patient could not cancel: only USSD
had "Cancel my ticket", so a patient who joined on the web and changed their mind held a place until the midnight
close. The ticket page polled every 30 seconds, so a check-in or a call could take up to 30 seconds to show.

## Decision

Bump `docs/architecture/openapi.yaml` to 0.2.7.

- Add `POST /web-tickets/{ticketId}/cancel`. The ticket id in the path is the key, exactly as for the read, so a
  page can only cancel its own ticket. It follows the USSD rule: a patient may cancel a `waiting` or `notified`
  ticket; once checked in or called it is staff's, and the answer is 409 `ticket-conflict` with the patient's view
  of the ticket. Both channels now call one function, `queue.patient_cancel`, which checks the status under the
  ticket's lock. It takes `Idempotency-Key` and counts against the read limit.
- The ticket page polls every 10 seconds, and once more when the patient comes back to the tab. At 6 reads a
  minute a page, the limit of 120 reads a minute per address leaves room for 20 open pages behind one address.

## Options we rejected

- **A cancel link in the SMS:** texts already carry the ticket link, which now has the button.
- **Server-sent events or WebSockets for the page:** more moving parts for a page that changes a few times an hour.
- **Polling every 5 seconds:** only 10 pages could share an address before the limit refuses them.
