---
title: Send the "come now" texts through Nalo, and keep Africa's Talking's format for USSD only
date: 2026-12-10
status: superseded by 2026-12-15-send-texts-through-the-shared-class-gateway.md
deciders: Joseph Etse, in PR #110 (#52); recorded by Eric Sunu for contract v0.2.3 (#112)
issue: "#112"
ai_used: yes
---

# Send the "come now" texts through Nalo, and keep Africa's Talking's format for USSD only

## Context

The design had one gateway, Africa's Talking's sandbox, for both USSD and SMS (contract v0.2, the C4 views, the hosting decision). Nobody on the team opened an Africa's Talking account. The "come now" text is a Must, and step 4 of the Milestone 2 demo on 10 Dec. The team had a working Nalo account and an approved sender ID, and a Nalo adapter already running in another app.

The contract's freeze rule asks for a `decisions/` file with every version bump ([freeze decision](2026-11-24-freeze-the-api-contract-at-v0-2.md)). Contract v0.2.3 marks the delivery report route as not built because of this choice, so it is recorded here.

## Decision

- **Texts go out through Nalo.** The outbox worker calls `send()` in `backend/app/sms.py`, which posts the text to Nalo's API. Joseph made this choice in PR #110 (merged 9 Dec) and sent a live test text through it.
- **USSD keeps Africa's Talking's format.** The USSD route (#53, PR #105) is unchanged. No session has gone through Africa's Talking yet; the demo plays the same form fields with `scripts/ussd.sh` (PR #109).
- **Delivery reports are not built.** The contract's route takes Africa's Talking's format, and Nalo's differs. Contract v0.2.3 says so, and changes no field.

## Options we rejected

- **Africa's Talking for SMS, as designed:** the team has no account, so no text could go out for the demo.

## Consequences

- A sent text stays `sent` and never becomes `delivered`. Building delivery reports needs Nalo's report format, a contract change and its own decision.
- `sms_outbox.provider_message_id` holds Nalo's job id ([data model](../docs/architecture/data-model.md)).
- Texts are real SMS to real phones. The requirement CON02 still says USSD and SMS run in the Africa's Talking sandbox only, with no real handsets, so it needs updating by the requirements owner.
- The Nalo key lives in `backend/.env`, which git ignores, and on the demo host in its own settings (#113), never in the repo.
- Nalo calls us for nothing, so sending texts needs no public address. Only USSD does.
- Changing the SMS provider again means changing `sms.py` alone: the worker calls nothing else.

## AI use

Claude Code wrote this record on 10 Dec from Joseph's change file for PR #110 (`changes/2026-12-09-sms-outbox-and-worker.md`) and the code on `main`. The decision itself is Joseph's. Eric has not yet read this file.
