---
title: Send the "come now" texts through the class's shared gateway, not our own Nalo account
date: 2026-12-15
status: accepted
deciders: Joseph Etse (Scrum Master), on 15 Dec 2026
issue: "#120"
ai_used: yes
---

# Send the "come now" texts through the class's shared gateway, not our own Nalo account

## Context

The [Nalo decision of 10 Dec](2026-12-10-send-texts-through-nalo-and-keep-africas-talking-for-ussd.md) sent texts through a Nalo key the team held. Since then we joined the class's shared USSD code `*920*260#` (#120, PR #123), which runs through a gateway another group hosts at https://kit.mesorablocks.online. That gateway can now also send SMS for each registered app, using the app ID and the secret we already get for USSD.

## Decision

- **Texts go out through the shared gateway.** `backend/app/sms.py` posts `{"to", "message"}` to `/api/apps/<app_id>/sms` with the header `X-App-Secret`. The worker is unchanged: it still calls `sms.send()` and nothing else.
- **One app ID and one secret for USSD and SMS.** They come from `USSD_GATEWAY_APP_ID` and `USSD_GATEWAY_SECRET` in the server's environment, never the repo. The Nalo settings (`NALO_SMS_API_KEY`, `NALO_SMS_SENDER_ID`) are gone.
- **Refusals are ordinary failed tries.** 403 (SMS not switched on), 422 (bad number or message), 429 (the day's 50 used) and 502 (the provider refused) all raise `SmsError`, so the worker retries after 30 s, 1, 2 and 4 minutes and then marks the text `failed`, as before.

## Options we rejected

- **Keep our own Nalo key:** it works, but it means a second set of credentials on the server for something the gateway now does with the ones we already hold.

## Consequences

- At most 50 texts a day for the app, Ghana numbers only. The demo needs far fewer. A clinic day with more patients would need its own provider again, which still means changing `sms.py` alone.
- SMS works only after the gateway admin switches it on for our app. Ask in the go-live issue at https://github.com/ASU-MICS-2028/shared-api/issues.
- The gateway's docs don't say which sender name the texts show. It will not be our approved `WSB` sender ID unless the gateway uses it.
- Delivery reports are still not built: the gateway offers none, so a sent text stays `sent`.
- The simulator rule from the [shared USSD decision](2026-12-11-answer-the-shared-ussd-code-in-its-own-signed-format.md) still holds: simulated sessions never make a ticket, so the worker never texts a number someone typed into the simulator.
- The offline board experiment is not affected. Its worker runs dry, with neither setting.

## AI use

Claude Code wrote the code change, its tests and this record on 15 Dec from the gateway's published docs. The decision is Joseph's.
