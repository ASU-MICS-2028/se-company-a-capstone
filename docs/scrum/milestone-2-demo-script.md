# Milestone 2 demo script (Thu 10 Dec 2026)

**What we show:** one OPD morning, end to end, on the real backend. A patient joins on the web, a second joins by USSD, staff run the queue on the board, a "come now" text goes out, and the board keeps working through a network cut. Then the documents.
**Length:** about 8 minutes of demo, then questions.
**Rehearsal:** Wed 9 Dec evening, the whole script once, timed, with every fallback tried at least once.

## Who does what

Proposed. Confirm or swap at the rehearsal.

| Part | Who | Screen |
|---|---|---|
| Opening and narration | Joseph | — |
| Web join (step 1) | Liza | Phone, or a narrow browser window on `/join` |
| USSD (steps 2 and 5) | Eric | Terminal, large font |
| Staff board (steps 3 and 5) | Kobina | Laptop on `/staff`, projected |
| The "come now" text (step 4) | Henry | His phone, held to the camera, and the outbox table |
| The documents (step 6) | Micheal | GitHub in the browser |

## Before the session (30 minutes ahead)

1. **One laptop runs everything:** `scripts/demo.sh`. It starts the database, the backend and the frontend, and loads `backend/.env`.
2. **`backend/.env` has the Nalo key and sender ID** (`NALO_SMS_API_KEY`, `NALO_SMS_SENDER_ID=WSB`). The file is git-ignored; never show it on screen.
3. **Fresh day:** an empty queue, so tickets start at `B-001`. To reset, stop the script, run `cd backend && docker compose down -v`, and start again.
4. **Board on the front desk:** open `http://localhost:5173/staff`, and turn on **This is the front desk** so it can take walk-ins offline.
5. **Two browser windows side by side:** the board (left) and the patient page `/join` (right). Close DevTools until step 5, but have Chrome's Network panel one click away.
6. **Terminal for USSD:** in the repo, font size large. Run `export PHONE=<team phone>` first, then test it: `scripts/ussd.sh test ""` must print the menu, then reset as in point 3.
7. **Phone for the text:** the web patient in step 1 uses a real team phone, typed live and never saved anywhere in the repo, so the "come now" text arrives on it. The USSD patient also uses a real team phone (Eric's), set in the terminal with `export PHONE=<number>` before the demo, never typed into the repo. The worker texts it too, so a made-up number could text a stranger; `scripts/ussd.sh` refuses to run without `PHONE`.
8. **Backup video:** a screen recording of the rehearsal's full run, on the desktop, ready to play.

## The run

| Step | Do | Say (one line) | Fallback if it fails |
|---|---|---|---|
| 1. Web join | On `/join`: enter the team phone, choose a travel band, join. The ticket page shows `B-001`, the place in line, and when to leave home. | "A patient joins from home and sees when to leave, not just a number." | Show the ticket page from the rehearsal recording. |
| 2. USSD join | `scripts/ussd.sh s1 ""`, then `scripts/ussd.sh s1 "1"`, then `scripts/ussd.sh s1 "1*3"`. The last screen shows `B-002`. | "Most patients have button phones, so USSD does the same in three screens." | Read the screens from `plans/53-ussd-callback-and-menu.md`. |
| 3. Board | The board shows both tickets, with masked phones only. | "Staff see one queue from every channel." | Refresh the board. If the backend is down, restart `scripts/demo.sh` and repeat steps 1–2 (about 1 minute). |
| 4. "Come now" text | `B-001` is first in line, so its "come now" text goes to the team phone. Hold the phone up. The patient "arrives": **Check in** `B-001`, **Call next patient**, then **Mark done**. | "The patient leaves home when the text says, so they wait at home, not on the bench. One tap calls the next person." | Show the queued message in the outbox table, and say the send needs the live gateway. |
| 5. Network cut | In Chrome DevTools on the board: Network → Offline. The board shows "Offline since …". Take a **New walk-in** at the desk: it gets `B-901`. **Check in** `B-002`. Meanwhile Eric cancels `B-002` by USSD: `scripts/ussd.sh s2 "2"`, then `scripts/ussd.sh s2 "2*1"`. Back online: the walk-in reaches the cloud, and the check-in of `B-002` shows under "Couldn't apply after the outage", because the patient cancelled first. | "Clinic internet drops. The desk keeps working, nothing is lost or done twice, and a clash is shown to staff instead of hidden." | Replay the offline part of the rehearsal recording. |
| 6. Documents | On GitHub: requirements and scenarios, diagrams (`docs/architecture/`), personas, flows and wireframes (`docs/ux/`), test plan, availability and the load test (`docs/quality/`). | "Every requirement traces to a test, and every design choice to a decision file." | — |

## Numbers to have ready for questions

- Load test: 2,501 of 2,501 requests served in 60 s, 95th percentile 66 ms (`docs/quality/availability-and-reliability.md`); the integrated run is in `docs/performance/2026-12-06-integrated-load-test.md`.
- Predicted wait: M/M/c MAE 8.3 min against naive 8.4 on simulated days (#72).
- Backend: 221 tests; CI runs them on every PR.
- Offline: walk-ins numbered `B-901` to `B-999`; the cloud stops at `B-900`, so numbers never clash.

## Likely questions

- **What if two desks go offline?** Only the front-desk board takes walk-ins offline; others are read-only. One clinic has one desk.
- **Why hold texts when the board is offline?** The cloud no longer knows who was called, so it waits instead of calling people in the wrong order.
- **What about patient data?** Phones are masked on every screen, the board's local copy holds masked numbers only, and phone numbers are to be removed after the retention period (#107).
