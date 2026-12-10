---
title: Behind a proxy, the rate limit counts whatever address the proxy reports
date: 2026-12-10
owner: Eric Sunu
tags: [deployment, security, backend]
issue: "#113"
---

# Behind a proxy, the rate limit counts whatever address the proxy reports

## What happened

The web join and status routes are rate-limited per client address (`backend/app/limits.py`). On the demo VM every request reaches the API from Caddy, so without help the API would count all patients as one client: Caddy's address.

uvicorn can read the real address from the `X-Forwarded-For` header, but only from a proxy it trusts (by default only `127.0.0.1`). Caddy runs in its own container, so we pinned the Compose network to `172.30.113.0/24` and set `FORWARDED_ALLOW_IPS` to that subnet. The API publishes no port, so only containers on that network can call it.

## What we learned

We had planned to test it by sending two different made-up `X-Forwarded-For` values through Caddy. They landed in the same bucket. That is correct: Caddy drops whatever `X-Forwarded-For` a caller sends and writes the address it actually saw. If it didn't, anyone could pick a new address for each request and never hit the limit.

So the test has three parts:

1. **Straight to the API from inside the network** (as Caddy would call it), with two different headers: two buckets. This proves uvicorn trusts the subnet.
2. **Through Caddy from one machine**, with a different made-up header each time: one bucket, 429 after the limit. This proves a header can't be spoofed.
3. **Through Caddy from a second machine** (another container): its own bucket, 200 while the first is at 429.

## Do this next time

- Never trust `X-Forwarded-For` from everyone (`*`) on a port the internet can reach.
- Look at the API's access log on the real host: each line must start with the visitor's public address. On the Mac test machine every request arrived from the network's gateway (`172.30.113.1`), so this last check needs the VM ([runbook](../deploy/README.md)).
