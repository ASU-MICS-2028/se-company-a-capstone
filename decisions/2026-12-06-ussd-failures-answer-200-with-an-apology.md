---
title: When the USSD menu fails, it still answers 200 with a short apology
date: 2026-12-06
status: accepted
deciders: Eric Sunu (backend owner, #8)
issue: "#53"
ai_used: yes
---

# When the USSD menu fails, it still answers 200 with a short apology

**Accepted on 10 Dec:** Joseph approved the pull request that added it (#105, merged), and the code on `main` follows it: `backend/app/ussd_api.py`.

## Context

Since contract v0.2.1, a route that needs the database answers 503 while the database can't be reached, and any other unexpected error is a 500. The board and the web page read those codes and retry.

A USSD patient never sees a status code. The phone shows whatever text the provider passes on. Africa's Talking's help centre says that when it can't get a proper answer from the callback URL (it names a status 500, and a reply that doesn't start with CON or END), the patient gets the provider's own generic message that the network has technical problems ([help article](https://help.africastalking.com/en/articles/483613-why-am-i-receiving-dear-customer-the-network-is-experiencing-technical-problems-and-your-request-was-not-processed-please-try-again-later-response-from-at-api), read on 6 Dec). The article doesn't mention 503 or timeouts by name, so we assume they are treated the same way. That is unverified until the sandbox.

## Decision

- Whatever fails on our side (the database is down, the clinic in configuration doesn't exist, a bug), the USSD callback answers **200** with `END Sorry, Twen has a problem right now. Please try again in a few minutes.`
- The error goes to the log with its traceback, never with the phone number.
- Only a wrong gateway secret gets a non-200 answer (403): that caller is not the provider, so there is no patient to tell.
- A failed join or cancel stores nothing under its session key, so the same step can be sent again and works once the fault is gone.

## Options we rejected

- **503, like every other route:** correct for a client that reads status codes, but the patient would see the network's message, blame their phone or their credit, and not know to try again.
- **A CON screen offering to retry:** the session would stay open on a failure we can't fix in seconds, and the patient pays for the time on some networks.

## Consequences

- Our availability measurement (NFR07, from `getHealth`) is unaffected: `/health` still answers 503 when the database is down.
- Monitoring can't count USSD failures from status codes. Count the log line `ussd: could not answer` instead.
- The contract's `ussdCallback` description says so (v0.2.2), as an exception to its 503 convention.

## AI use

Claude Code read the help article, drafted this decision and wrote the code and tests for it while building #53. The article's words are paraphrased, not quoted, because only a summary of the page was read. Eric has not yet read this file.
