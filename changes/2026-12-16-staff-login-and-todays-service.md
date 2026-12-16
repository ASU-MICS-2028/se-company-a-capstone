---
title: Staff sign in with a role account, and set whether the prescriber is in today
date: 2026-12-16
owner: Joseph Etse
contributors: none
issue: "#91, #54"
pr: "#<PR number, once open>"
ai_used: yes
---

# Staff sign in with a role account, and set whether the prescriber is in today

## What changed

Staff now sign in. There is one account per role, `nurse`, `records` and `admin`, and each role may do only its own
actions; anything else answers 403. `POST /auth/login` gives a bearer token for 24 hours and `POST /auth/logout`
ends it. Passwords are kept only as scrypt hashes. `python -m app.seed accounts ...` makes the three accounts and
prints any password it made up, once. The old seeded tokens still work, as `admin`, so the experiment harness, the
demo script and CI need no change.

The board has a sign-in page (with the wrong-password message), a sign-out button, and the sidebar names the signed-in
account instead of "Ama B., Front desk". `/staff` sends a laptop with no token to sign in; a signed-in laptop keeps
working offline. Buttons a role may not use are hidden.

Staff can also set today's service. The "Prescriber in today" label has a Change button that opens the "Today's
service" dialog: a switch, a note and a preview of what patients will read. The USSD menu's first screen then says
"Doctor in today." or "Doctor away today." with as much of the note as fits, and while the prescriber is away the
"come now" text says so too. Each change is logged as a `status_changed` event with who made it.

The contract is now v0.2.5, migration `0005` adds the tables, and the backend and deploy READMEs say how to seed the
accounts on the server.

## Why

The proposal promised role-based login ([decision of 3 Dec](../decisions/2026-12-03-role-based-staff-login-with-seeded-accounts.md), #91),
and patients told us they want to know before they travel whether the prescriber is in (research finding F1, #54).
The choices are in [the roles and login decision](../decisions/2026-12-16-staff-roles-and-login.md),
[the contract decision](../decisions/2026-12-16-contract-v0-2-5-staff-login-and-service-status.md) and
[the #54 plan](../plans/54-service-status-today.md).

## Who did what

| Person | Part |
|---|---|
| Joseph Etse | Asked for both items, set the limits (keep the old token and the offline board working) |

## AI use

| Part of the change | Tool | What the AI did |
|---|---|---|
| Login, roles, migration, seed and their tests | Claude Code | Chose the shape within Joseph's brief, wrote the code and 13 backend tests |
| Today's service: endpoint, USSD line, text line and their tests | Claude Code | Wrote the code and 10 backend tests, including every screen at its longest |
| Sign-in page, sign-out, sidebar, route guard, Today's service dialog | Claude Code | Built them from Liza's Figma frames and wrote 9 frontend tests |
| Contract v0.2.5, data model, READMEs, decisions, plan | Claude Code | Wrote them |

## How to check it

- `cd backend && pytest -q tests/test_auth.py tests/test_service_status.py` (with a database running), then all of
  `pytest -q`.
- `cd frontend && npx vitest run src/staff` and `npm run build`.
- By hand: seed the accounts, start the API and `npm run dev` with `VITE_API_BASE_URL=/api`, open `/staff`. You land
  on the sign-in page. A wrong password shows "That didn't work. Check the account and password." Sign in as
  `nurse`, press Change, untick "Prescriber in today", type a note and save: the label reads "Prescriber away today"
  and the log says who did it. Dial the USSD menu: the first screen shows "Doctor away today." and the note.
