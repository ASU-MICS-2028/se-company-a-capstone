---
issue: 53
title: "USSD callback and menu: join, check and cancel from a button phone"
workstream: backend
owner: Eric Sunu
status: done
milestone: M2 Core demo
depends_on: "#44, #50, #51"
---

# USSD callback and menu

Issue: [#53](https://github.com/ASU-MICS-2028/se-company-a-capstone/issues/53). Part of [#8](https://github.com/ASU-MICS-2028/se-company-a-capstone/issues/8). Sprint 4 item 7, due Wed 9 Dec.

## Goal

A patient with a button phone joins the queue, checks their place and cancels, by dialling a USSD code. This is our primary persona's channel (Adwoa), and two steps of the Milestone 2 demo (10 Dec): step 2, a patient joins by USSD; step 5, a patient cancels by USSD while the board is offline.

**USSD in one paragraph.** The patient dials a code such as `*384*1234#`. The phone network opens a session and Africa's Talking (our gateway) posts to our callback once for each step: the session id, the phone number (which the network supplies, so it is verified, unlike the web page's) and `text`, every input so far joined by `*`. We answer in plain text: `CON ...` shows a screen and waits for a reply; `END ...` shows a last screen and closes the session. Each reply has at most 160 characters and must come within about 10 seconds.

## Done when

- [x] `/gateway/{secret}/ussd` handles the Africa's Talking session format.
- [x] Menu: join the queue, choose a travel band, check your place and predicted wait, cancel.
- [x] Every reply fits the contract's length limit, and a test checks every screen.
- [x] Repeated or retried requests don't create duplicate tickets.
- [ ] Tested in the sandbox simulator through the dev tunnel. **Not done:** the team has no Africa's Talking account. `scripts/ussd.sh` (#109) posts the same form fields to the same endpoint, and it is what the demo uses. The sandbox test moved to #113 as an optional box, because the cloud VM gives the public address the sandbox needs. The steps are still in the backend README, "In the Africa's Talking sandbox".
- [x] The secret is compared in constant time, refused when unset, and never reaches the access log (checked on a live server).
- [x] No full phone number in any log, event or stored answer (tested with the log captured, and on a live server).
- [x] Contract v0.2.2: the menu without the language screen, the leave-home time, the error rule. Redocly: valid.

## Scope (decided for this build)

- **English only, no language screen** ([decision](../decisions/2026-12-06-the-ussd-menu-is-english-only-with-no-language-screen.md)). Joining takes three screens, as USE03 asks: menu, travel band, ticket. Twi is a possible later feature.
- **No service status screen.** #54 is a Should, after the demo.
- **One clinic, from configuration** ([decision](../decisions/2026-12-06-the-ussd-code-serves-one-clinic-set-in-config.md)): `TWEN_USSD_CLINIC_ID`, default `demo-opd`.
- **Failures still get a screen** ([decision](../decisions/2026-12-06-ussd-failures-answer-200-with-an-apology.md)): 200 with an `END` apology, never a 500 or 503.
- **No SMS.** The ticket screen promises a text; sending it is the outbox (#52, Henry).

## The screens

Each length is the longest the screen can be: code `B-999`, 999th in line, a 40-character clinic name, a note for a wrong choice where the screen has one. The limit is 160. A test renders every one of these (120 kinds of ticket, every status, wait shape, band and hold time, each shown four ways: 480 screens) and checks the length and that every character is in the GSM 7-bit alphabet.

| Screen | Example | Longest |
|---|---|---|
| First screen | `CON Twen: Demo District Hospital OPD` / `1. Join the queue` / `2. Check my ticket` | 87 (108 with the note `Please reply 1 or 2.`) |
| Travel band | `CON How long does it take you to get here, including waiting for transport?` / `1. Under 15 min` / `2. 15-30 min` / `3. 30-60 min` / `4. Over 1 hour` | 132 (153 with the note) |
| New ticket | `END Ticket B-047. 26th in line. Expected 10:30-11:00. Leave home by 09:30. We will SMS you when to leave.` | 106 |
| Already has a ticket (any channel) | `END You already have ticket B-047. 26th in line. ...` | 124 |
| Check my ticket (waiting or notified) | the ticket, then `1. Cancel my ticket` | 127 (153 with the note `Please reply 1 to cancel.`) |
| Check my ticket (arrived) | `END Ticket B-047. 3rd in line. Expected 10:30-11:00. You are checked in. Please wait nearby.` | 99 |
| Check my ticket (called) | `END Ticket B-047. It is your turn. Go to the desk now.` | 54 |
| Cancelled | `END Ticket B-047 is cancelled. Dial again and choose 1 if you need to join.` | 75 |
| No ticket | `END You have no ticket in the queue today. Dial again and choose 1 to join.` | 75 |
| Apology | `END Sorry, Twen has a problem right now. Please try again in a few minutes.` | 75 |

What the ticket lines say, by status:

- **waiting:** the expected range, then when to leave home (USE05: the start of the range minus the top of the travel band, 15, 30, 60 or 90 minutes). If that time has passed: `Leave home soon.`, as the web page does, because `Leave now` waits for the come-now text. Then `We will SMS you when to leave.`
- **notified** (the come-now text was queued): `Leave home now.`, and the hold time once the outbox sets it.
- **arrived:** `You are checked in. Please wait nearby.` No cancel choice: the contract's state table lets only staff cancel an arrived ticket.
- **called:** `It is your turn. Go to the desk now.`
- **No staff on duty** (no predicted wait): the range and the leave-home time are left out.
- **A range that runs past midnight** can't be two clock times: `Expected after 23:00.`, or `You may not be seen today.` if it starts tomorrow (the midnight close cancels what is still open).

## What it builds

| File | What changed |
|---|---|
| `backend/app/ussd_api.py` (new) | The route, reading the inputs in order, the two writes, and every screen's text. |
| `backend/app/gateway.py` (new) | The secret check and the access-log filter, shared with the delivery-report callback (#52). |
| `backend/app/staff_api.py` | `write()` is split: `run_once()` does the work and returns the status and body; `write()` sends them as JSON. The USSD route calls `run_once()` and answers in plain text. Nothing else changes for the board or the web page. |
| `backend/app/queue.py` | `move()` takes an optional `actor`, so a patient's cancel logs `actor: patient`. New `active_ticket()`: the phone's active ticket, from any channel. |
| `backend/app/main.py` | One line: include the USSD router. |
| `backend/tests/test_ussd.py` (new) | 45 tests. |
| `docs/architecture/openapi.yaml` | v0.2.2, descriptions only: the `ussdCallback` description and examples; then, from a second check, the `Language` line (Twi is no longer a Should) and the `TicketStatus` table (the midnight close, and the call on a chosen ticket). |
| `docs/architecture/data-model.md` | The `ussd` key scope, and the field map row for the USSD session id. |
| `backend/README.md` | The USSD section: variables, a curl session, the sandbox steps. |

## Choices made where the contract is silent

A reviewer can disagree with any one of these:

1. **Inputs are read in order.** A wrong input stays in `text`: after 1, then 9, then 3, it is `1*9*3`. Reading by position would take 9 as the band. The route walks the inputs like the patient walked the screens, and only the last input decides whether to show a note.
2. **A phone that already has a ticket is not asked the band question.** Choosing 1 shows that ticket at once (FR06), whichever channel issued it.
3. **Joins and cancels run at most once per session.** Each stores its first screen under the key `join:` or `cancel:` plus a SHA-256 of the session id, in the same `idempotency_keys` table the board and web page use (scope `ussd`). The hash keeps any session id inside the column's 128 characters. The stored request also covers the phone and the band, so the same session id with another phone gets the apology, never the first patient's ticket. The phone rule alone was not enough: see the [learning](../learnings/one-ticket-per-phone-does-not-make-a-late-ussd-retry-safe.md).
4. **A patient may cancel only a waiting or notified ticket**, as the contract's state table says. Arrived and called tickets show no cancel choice; sending 1 anyway shows the ticket's screen again.
5. **The form is read with Python's own parser,** not FastAPI's `Form`, which needs another package (`python-multipart`, not installed) and would add a line to `requirements.txt` that Henry's delivery report will want too.
6. **The phone number** has its spaces removed and a missing `+` put back (a bare `+` in a form body arrives as a space: [learning](../learnings/a-plus-sign-in-a-form-body-arrives-as-a-space.md)), and must then be E.164, or the patient gets the apology.
7. **One secret for both gateway callbacks,** `TWEN_GATEWAY_SECRET`, because the contract has one `gatewaySecret` for both. Unset or empty, every call is 403. It is compared as bytes with `hmac.compare_digest`, because on text with a non-ASCII character that function raises an error, which would be a 500.
8. **The access log** goes through a filter on uvicorn's access logger that rewrites any `/gateway/<anything>` path to `/gateway/{secret}`. It covers the delivery report, wrong secrets, 404s and 405s too.
9. **The clinic name on the first screen** is cut to 40 characters and cleaned to plain letters (`Twɛn` becomes `Twen`), because it is free text in the database.
10. **A last guard** on every reply replaces any character outside the GSM-safe set and cuts at 160, logging an error. The tests make sure it never has to.
11. **Clock times** are Accra's (UTC+0, a fixed zone, so the app needs no time zone database, which slim Docker images can lack), `HH:MM`, from the same `predictedWait` the board and web page get: the USSD screen reuses the ticket the queue builds, so the predictor is the same one.

## How it was checked

- `pytest -q` (in `backend/`, own database `twen_ussd`): 221 passed (176 before, 45 new). `ruff check .`: clean.
- **The session key, broken on purpose.** With the key removed (the join and cancel run with no key), 5 tests failed. The two that matter: a late retry of a join issued a second ticket (`B-002`), and a late retry of a cancel cancelled the patient's next ticket (`B-002`). Key put back: all pass.
- **Every screen** at its longest, as in the table above; and the contract's examples are checked against what the code renders.
- **Live server** (uvicorn on a free port, debug logging): a whole session with curl. The first screen, a wrong band (note shown), the ticket, the same step sent again (the same screen, one ticket), a second dial (`You already have ticket B-001`), check, cancel, the cancel sent again (the same screen), check again (no ticket), a wrong secret (403), and a `+` sent unencoded (the right number). The board's queue and events showed the tickets with `channel: ussd` and the cancel with `actor: patient`. The server's log had 0 lines with the secret and 0 with either phone number; its access lines read `POST /gateway/{secret}/ussd`, the 403 included.
- **Database unreachable** (a second server pointed at a closed port): every step answered 200 with the apology; `/health` answered 503; the log named `OperationalError` with no phone and no secret.
- **Demo step 5:** a test cancels by USSD, then replays the board's offline tap on that ticket. The replay gets 409 `ticket-conflict` with the ticket as cancelled, so staff see what happened.
- Contract: `pnpm --package=@redocly/cli@1.25.0 dlx redocly lint docs/architecture/openapi.yaml`: valid, the same 2 ignored problems as before.

**Not run locally:** the frontend's contract test (it reads the contract and checks the mock; it uses npm's lockfile and runs in CI). The Africa's Talking sandbox (no account yet).

## Not yet verified

- Whether Africa's Talking always sends the `+` in `phoneNumber` (data model, open question 9). The route copes either way.
- That the provider shows its generic error for a 503, not only a 500 (its help page names a 500). The route never sends either.
- How the simulator and real handsets show a 153-character screen. The contract's limit is 160, so it should fit.

## Risks

- **The sandbox is untested until Eric opens the account.** The format follows the contract and the provider's documented fields. If something differs (a field name, the `+`), the fix is in `answer()` and `phone_number()`.
- **A screen shows the position** (`26th in line`), as the contract and FR01 ask. The web page shows only when to leave, from a team decision of 27 Nov noted in `frontend/src/patient/travel.ts`. The two channels differ on purpose for now; the team may want one rule.
- **One secret for both callbacks.** If the delivery-report URL leaks, the USSD URL leaks with it. Both are set in the same provider account, so separate secrets would add little.
