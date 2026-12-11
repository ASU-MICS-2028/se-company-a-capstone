---
title: The patient ticket shows the place in line, with no clinic chip and no Twi switch
date: 2026-12-10
status: accepted
deciders: Joseph Etse (Scrum Master)
issue: "#10"
ai_used: yes
---

# The patient ticket shows the place in line, with no clinic chip and no Twi switch

## Context

The Figma Direction A restyle (page 04) raised three questions about the built patient pages:

1. FR04 and the USSD screen ("26th in line") show the place in line, but a comment in `frontend/src/patient/travel.ts` said the patient never sees how many people are ahead (an early prototype choice, 27 Nov).
2. The new design has a clinic name chip, but `PublicTicket` in the contract has no clinic name.
3. The join page had an English/Twi switch, but the team chose English only on 3 Dec ([English only](2026-12-03-english-only-twi-is-a-future-feature.md)).

## Decision

1. **Show the place in line** on the web ticket page, worded as on USSD ("3rd in line"). Button-phone and web patients see the same thing ([3 Dec decision](2026-12-03-button-phones-get-everything-smartphones-get.md)).
2. **No clinic chip for now.** Adding the clinic name to `PublicTicket` is a contract change; we may do it after the demo.
3. **Hide the Twi switch.** The web join page asks for English texts. The translation code stays, so the switch can come back.

The restyle to Direction A waits until after the Thursday demo.

## Options we rejected

- **Keep the place hidden on the web page:** web and USSD patients would see different things, against FR04.
- **Add the clinic name to `PublicTicket` now:** a contract change days before the demo.
- **Delete the language code:** Twi is a possible future feature, so hiding is cheaper to undo.

## Consequences

- The web ticket shows "Nth in line" while the ticket is waiting, notified or checked in. Once called or closed, the contract sends no position, so nothing is shown.
- A phone that had picked Twi earlier now gets English texts.
