---
title: Run the board against the real backend early, not only the mock
date: 2026-12-05
owner: Kobina Opei Jr.
tags: [integration, testing, contract, frontend]
issue: "#18"
---

# Run the board against the real backend early, not only the mock

## What happened

The staff board was built and tested against an in-memory mock that follows the contract. On 5 Dec we pointed the same board at the real backend (the stacked backend PRs #70 to #95, run locally). Joining, checking in, calling, marking done and a backend outage with replay all worked first time. One thing did not: a walk-in issued while online. The board sends its own `id` with every walk-in, so it can find the ticket after a refresh (one path online and offline, decision #77). Contract v0.2.1 and the backend take an `id` only together with an offline `code`, so the backend answered 422. The mock accepted it, so no unit test could catch it.

## What we learned

- A mock can drift from the backend in small rules, such as "these two fields go together". Each side passed its own tests.
- One integration test that sends what the real screen sends finds this in seconds.

## Do this next time

Run the integration tests (`scripts/demo.sh --test`) whenever the contract or a backend PR changes, and before calling a frontend step done. When the mock and the backend disagree, fix the contract first, then both.

## Related

- [Offline board decision (PR #77)](https://github.com/ASU-MICS-2028/se-company-a-capstone/pull/77)
- [Contract v0.2.1 (PR #80)](https://github.com/ASU-MICS-2028/se-company-a-capstone/pull/80)
