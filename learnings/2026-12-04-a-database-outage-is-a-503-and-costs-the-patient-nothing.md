---
date: 2026-12-04
title: A database outage is a 503, and it shouldn't cost the patient a try
owner: Eric Sunu
tags: [backend, dependability]
issue: "#59"
---

# A database outage is a 503, and it shouldn't cost the patient a try

## What happened

Joseph's availability test (#88) stopped the database and found that a web join answered 500. A 500 says "our code broke", so a client gives up. A 503 says "try again soon", which was the truth.

Fixing that showed a second problem. The rate limits count a try before the database is touched. So a patient who tapped "join" five times during an outage was then locked out for an hour, on a fault that was ours.

## What we learned

- PostgreSQL gives each error a code (`SQLSTATE`). No code, or one starting `08`, means we never got through. `57P` means the server is shutting down or starting up. Those are outages: answer 503. Any other code (a deadlock, a cancelled query) is a real fault: still 500.
- A limit that runs first must give the try back when the failure is ours.
- A retry is only safe because of the `Idempotency-Key`. A connection cut after the ticket was saved but before the answer arrived would otherwise make two tickets.

## What to do

- Treat outages and bugs differently in every handler: 503 for the first, 500 for the second.
- When a limit counts tries before the work, give the try back if the work fails on our side.
- Test an outage for real: stop the database under a running server. Our tests use a dead address and `pg_terminate_backend`.
