---
title: Keep phone numbers 30 days after the service day, then remove them
date: 2026-12-03
status: accepted
deciders: Joseph Etse (Scrum Master) decides
issue: "#5"
ai_used: yes
---

# Keep phone numbers 30 days after the service day, then remove them

**Accepted on 17 Dec** by Joseph Etse (Scrum Master), for the team: the code and documents on `main` follow it.

## Context

The queue stores a patient's phone number only to send the "come now" text. The proposal (§7) said 30-day deletion. The data model draft (PR #62, OQ8) proposed 7 days. The requirements draft (#5, PR #86) asked which to use.

Ghana's Data Protection Act, 2012 (Act 843), s.24, says personal data must not be kept longer than the purpose needs. The exceptions (s.24(2)) are a legal requirement, the person's consent, or historical, statistical or research use. Data kept under an exception must still be protected (s.24(3)).

The hospital's medical record is separate. It falls under the Ministry of Health's 2015 Guidelines for the Retention Periods of Medical Records. The queue's phone number is not part of that record.

## Decision

- Delete or null each ticket's phone number 30 days after the ticket's service day.
- Keep ticket and event history with no phone numbers, for records and statistics (s.24(2)), behind staff access control (s.24(3)).

30 days leaves time for complaints and audits about a visit.

## Options we rejected

- **7 days (PR #62, OQ8):** too short to look into a complaint or an audit question about a visit.
- **Keep phone numbers indefinitely:** not defensible. The notification purpose ends with the visit, so s.24 does not allow it.
- **Delete the whole ticket:** loses the history the paper and the administrator's numbers need. Without the phone number, the history is no longer about a person we can contact.

## Consequences

- NFR17 in the requirements matrix uses 30 days.
- The backend (#8) needs a daily clean-up job that nulls phone numbers older than 30 days, with a test. The data model (PR #62) should change OQ8 from 7 to 30 days.
- The ethics section (#14) can cite this rule.
- We did not retrieve the MoH 2015 guideline's retention figures. They govern the hospital's medical record, not this queue.

## Sources

- [Data Protection Act, 2012 (Act 843), GhaLII](https://ghalii.org/akn/gh/act/2012/843/eng@2012-05-18), s.24(1)–(3). The page refused an automated fetch on 3 Dec, so the wording above follows Joseph's reading, not a fresh copy.
- [DLA Piper, Data protection laws of the world: Ghana](https://www.dlapiperdataprotection.com/index.html?c=GH&t=law).

## AI use

Claude Code drafted this file from Joseph's answer of 3 Dec. Joseph set the rule, the 30 days, the reasons and the sources.
