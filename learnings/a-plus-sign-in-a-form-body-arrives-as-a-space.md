---
title: A plus sign in a form body arrives as a space, so phone numbers need care
date: 2026-12-06
owner: Eric Sunu
tags: [backend, integration, data]
issue: "#53"
---

# A plus sign in a form body arrives as a space, so phone numbers need care

## What happened

Africa's Talking posts USSD steps as a form (`application/x-www-form-urlencoded`), with the phone number in E.164, like `+233244000111`. In that encoding a bare `+` stands for a space. The example smoke-test command in the #53 brief used `curl -d 'phoneNumber=+233...'`, which sends the `+` unencoded. A review before the first run caught it, and a test confirmed it: the server reads ` 233244000111`.

## What we learned

- Whether a `+` survives depends on the sender encoding it as `%2B`. A careful sender does; a hand-written test or a simulator might not.
- Tickets compare phone numbers as exact text (one active ticket per phone). So `+233...` from the web page and ` 233...` from USSD would look like two patients.
- The USSD route now strips spaces, puts back a missing `+`, and refuses anything that isn't E.164. A test posts the `+` unencoded and checks the ticket's masked phone is `+233 24*****11`.

## Do this next time

Send form fields with `curl --data-urlencode`, not `-d`. Normalise every phone number at the edge, where it enters the system, and test the unencoded case. Whether Africa's Talking itself always sends the `+` is still to be seen in the sandbox (data model, open question 9).

## Related

- [The decision to treat web phone numbers as unverified](../decisions/2026-11-24-treat-web-phone-numbers-as-unverified.md)
