---
title: Three staff roles, a login that hands out the board's usual bearer token, and scrypt for passwords
date: 2026-12-16
status: accepted
deciders: Joseph Etse (Scrum Master), for Eric Sunu (backend owner, #8) and Kobina Opei Jr. (frontend owner, #10) to confirm
issue: "#91"
ai_used: yes
---

# Three staff roles, a login that hands out the board's usual bearer token, and scrypt for passwords

**Accepted on 17 Dec** by Joseph Etse (Scrum Master), for the team: the code and documents on `main` follow it.

## Context

The [decision of 3 Dec](2026-12-03-role-based-staff-login-with-seeded-accounts.md) says staff log in with a role
account, one seeded account per role, with passwords stored only as hashes. It left the API shape and the roles to
the backend owner. The board already sends `Authorization: Bearer <token>` on every staff call, keeps working
offline, and the experiment harness, `scripts/demo.sh` and CI all seed a token with `python -m app.seed`. Liza's
hi-fi sign-in frame names the roles: nurse, records and administrator.

## Decision

- **Roles.** `nurse`, `records` and `admin`, as in the Figma frame:

  | Action | nurse | records | admin |
  |---|---|---|---|
  | Read the board: the queue, the events, a ticket | yes | yes | yes |
  | New walk-in, check in, cancel | yes | yes | yes |
  | Call next or call this ticket, mark done, mark missed, recall, move up | yes | no | yes |
  | Today's service (#54) | yes | no | yes |
  | Settings: staff on duty, hold window | no | no | yes |

  Records registers patients at the window. The nurse runs the queue: calls patients and moves the urgent
  ones up. Only the administrator changes the numbers the predicted waits use. Anything else answers 403.
- **Login.** `POST /auth/login` takes the account and password and answers with a random bearer token for 24 hours.
  The database keeps only the token's SHA-256, in a new `staff_sessions` table. `POST /auth/logout` deletes it. The
  staff routes look a token up in `staff_sessions` as well as in `staff_users`, so nothing else in the API changes.
- **Old tokens still work, as admin.** A staff user seeded with a token before login keeps it and becomes `admin`.
  The harness, the demo script and CI keep working with no change.
- **Passwords as scrypt hashes,** from Python's own `hashlib` (cost 2^14, block size 8, a 16-byte random salt each).
  scrypt is a standard slow, salted hash, like bcrypt and argon2, so no new package is needed. A wrong password and
  an unknown account get the same 401, and an unknown account still costs one hash, so the timing gives nothing away.
  Sign-in tries are rate-limited per address, like the web join.
- **Seeding.** `python -m app.seed accounts <clinic> <name> <prefix>` makes the three accounts, named after their
  roles, not after people. Each password comes from `TWEN_PASSWORD_<ROLE>`, or is made up and printed once. No
  password is ever in the repository.
- **The board.** A sign-in page (Figma "Sign in" and "wrong password"), a sign-out button, and the sidebar shows the
  signed-in account. `/staff` goes to the sign-in page only when the board talks to the real API and this laptop has
  no token. A laptop that is signed in keeps working offline: nothing asks the network before the board opens. The
  board hides the buttons a role may not use, so a 403 doesn't happen in normal use.

## Options we rejected

- **A framework (OAuth2 with JWTs, a sessions library):** more moving parts for one clinic, and a JWT can't be
  ended at sign-out without a list of ended tokens anyway.
- **Replace the old token with login only:** it would break the experiment harness while another teammate runs it,
  and the demo script.
- **One token per user, replaced at each login:** signing in on a second laptop would sign the first one out.
- **bcrypt or argon2 through a new package:** they would do the same job as stdlib scrypt, with one more dependency
  to pin and build.
- **Sessions that never end:** a lost laptop would stay signed in for good. 24 hours covers a clinic day.

## Consequences

- Login names are global, not per clinic: `staff_users.id` is the username. Fine for one demo clinic. The seed refuses a name that already belongs to another clinic instead of moving it, so a second clinic needs its own names.

- Contract v0.2.5 adds the two routes, the 403 answers and the role table
  ([decision](2026-12-16-contract-v0-2-5-staff-login-and-service-status.md)).
- Migration `0005` adds `role`, `password_hash` and `staff_sessions`.
- The frontend copies the role table to hide buttons. If the table changes, change `backend/app/staff_api.py` (`MAY`)
  and `frontend/src/staff/session.ts` together. The backend's answer is the one that counts.
- A session that runs out while the board is offline shows the board's existing "Signed out" bar when the connection
  is back; taps wait on the laptop until someone signs in again.
- The token link of 10 Dec still works; it can be retired once every demo laptop signs in.

## AI use

Claude Code chose the shape within the brief Joseph gave (reuse the token mechanism, no framework, keep the old
token working), wrote the code, the tests and this record. Joseph has not yet reviewed it; Eric and Kobina confirm it
when they review the pull request.
