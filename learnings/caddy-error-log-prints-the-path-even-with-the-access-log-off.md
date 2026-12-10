---
title: Caddy's error log prints the request path even with the access log off
date: 2026-12-10
owner: Eric Sunu
tags: [deployment, security, logging]
issue: "#113"
---

# Caddy's error log prints the request path even with the access log off

## What happened

The USSD callback's path carries the gateway secret (`/api/gateway/<secret>/ussd`). So the demo's Caddyfile has no `log` directive, which means Caddy keeps no access log. In a local test we stopped the API and sent one USSD request. Caddy answered 502 and wrote an error line that held the whole path, secret included.

Caddy logs every failed request (a 502 because the API is down, for example) with its method, host, path and headers. That error log is on by default and separate from the access log.

## What we learned

Turning the access log off is not enough. Every log that can print a request has to be checked, and the check must make the request fail, because the error log only speaks then.

Caddy already hides the `Authorization` header in these lines (it showed `REDACTED`), so the staff token was safe. The path was not.

## Do this next time

- Filter the field at the source, for every logger. The global block in `deploy/Caddyfile` rewrites `request>uri` so the secret becomes `HIDDEN`:

  ```
  {
  	log {
  		format filter {
  			request>uri regexp ^/api/gateway/[^/?]+ /api/gateway/HIDDEN
  		}
  	}
  }
  ```

- Test it the way it fails: stop the API, send the request, then `docker compose logs caddy | grep -c <secret>` must print 0.
- Prefer secrets in headers over secrets in paths when the caller allows it. Africa's Talking can't sign its calls or add a header, so here the path is the only place.
