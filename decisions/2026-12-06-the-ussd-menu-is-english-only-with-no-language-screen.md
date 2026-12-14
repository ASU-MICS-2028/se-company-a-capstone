---
title: The USSD menu is English only, with no language screen
date: 2026-12-06
status: accepted
deciders: Eric Sunu (backend owner, #8)
issue: "#53"
ai_used: yes
---

# The USSD menu is English only, with no language screen

**Accepted on 10 Dec:** Joseph approved the pull request that added it (#105, merged), and the code on `main` follows it: `backend/app/ussd_api.py`.

## Context

Contract v0.2.1 starts the USSD menu with a language screen (1 English, 2 Twi). On 3 Dec Joseph [moved Twi to Won't](2026-12-03-english-only-twi-is-a-future-feature.md): every message is in English, and Twi is a possible future feature. That decision left the language screen to the backend owner, because dropping it changes the contract.

Requirement USE03 in [the requirements matrix](../docs/requirements/requirements-matrix.md) asks that joining by USSD takes at most three screens, and says the language screen asks nothing useful when there is only one language. Liza's [persona decision](2026-12-06-adwoa-reads-short-english-menus.md) of 6 Dec says Adwoa, our primary persona, reads short English menus she uses often, such as MoMo `*170#`.

## Decision

- The USSD menu has no language screen. Its first screen names the clinic and offers 1 Join the queue and 2 Check my ticket.
- Every USSD ticket is stored with `language: en`.
- The contract moves to v0.2.2. Only the description of `ussdCallback` changes (the menu, the leave-home time from [the button-phone decision](2026-12-03-button-phones-get-everything-smartphones-get.md), and the error rule from [the apology decision](2026-12-06-ussd-failures-answer-200-with-an-apology.md)). No field, path or schema changes, so no client breaks.

## Options we rejected

- **Keep the screen with English as the only choice:** one more step on every dial that changes nothing. On a button phone each step is a wait on the network, and USE03 caps joining at three screens.
- **Keep the screen with Twi falling back to English:** it would offer patients a language they then never see.

## Consequences

- Joining takes three screens: the menu, the travel band, the ticket.
- If Twi comes back, the language screen comes back with a new contract version, and every Twi screen must be checked in the sandbox: ɛ and ɔ are outside the GSM 7-bit alphabet, and on some networks that cuts a screen to 70 characters.
- The `language` field stays in the contract and the database, so Twi can return without a migration.

## AI use

Claude Code drafted this decision and the contract wording from the 3 Dec decision, USE03 and the persona decision, while building #53. The choice to drop the screen was given as decided in the brief Eric's session wrote for the #53 build; Eric has not yet read this file.
