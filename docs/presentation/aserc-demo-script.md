# ASERC live demo script (Fri 18 Dec 2026)

**What we show, in 5 minutes:** a patient joins from a button phone on `*920*260#`, staff see the ticket on the board, the "come now" text arrives on the phone, and the board keeps working through a network cut, with the clash shown to staff. Everything runs on the deployed VM, <https://34.155.161.246.sslip.io>.
**Practice run:** 17 Dec, the whole script once, timed, with every fallback tried at least once ([plan 16](../../plans/16-aserc-talk-and-live-demo.md)).
**Backup:** a screen recording of the practice run (see "Backup recording" below).

## Who does what

As on the demo slide (agreed 17 Dec).

| Part | Who | Screen |
|---|---|---|
| Narration | Micheal | None |
| The phone: USSD join and the text | Eric | A team phone, held to the camera |
| The staff board | Kobina | Laptop on `/staff`, projected |
| A second patient joining on the web | Liza | A team phone on `/join` |
| Fallbacks and the backup video | To agree at the practice run | Second laptop |

If the shared USSD code fails, the deck's last backup slide plays the USSD screens step by step (`docs/media/ussd-join.gif`).

## Before the session (30 minutes ahead)

1. **The VM is up:** `https://34.155.161.246.sslip.io/api/health` shows `{"status":"ok","database":"ok"}`.
2. **The queue is quiet.** Tickets reset each day, so on 18 Dec the queue starts empty. If anyone tested on the morning of the 18th, mark those tickets done or cancelled on the board, so the demo patient is first in line and the text goes out at once.
3. **Board signed in before the talk** as the nurse account (passwords come from the team, never on screen or in the repo). Turn on **This is the front desk**, so the board can take walk-ins offline.
4. **Board in Chrome with DevTools one click away** (Network panel, to switch the laptop offline in step 4).
5. **The phone has signal and credit for USSD**, and screen mirroring or a camera ready. Dial `*920*260#` once to check the menu shows Twɛn, then press cancel.
6. **The fallback laptop:** the kit's web simulator open at <https://kit.mesorablocks.online>, and a terminal ready for `scripts/ussd.sh` (see the last fallback below). The backup video on its desktop.

## The run

| Step | Do | Say (one line) | Fallback if it fails |
|---|---|---|---|
| 1. USSD join (1 min) | On the phone: dial `*920*260#`, choose `2` (Twɛn), then `1` (Join the queue), then `4` (Over 1 hour). The last screen shows the ticket, for example `B-001`, and when to leave home. | "Most patients have button phones, so the whole join works over USSD, with no data and no app." | Show the menus in the kit's web simulator (it never saves a ticket). If a ticket is needed, use `scripts/ussd.sh` against the VM. |
| 2. The board (30 s) | The ticket appears on the board with the phone masked. | "Staff see one queue from every channel: USSD, the web and the desk." | Refresh the board. |
| 3. "Come now" (1 min) | Nobody is ahead, so the worker sends the "come now" text within seconds. Hold the phone up. Then on the board: **Check in**, **Call next patient**, **Mark done**. | "The text tells the patient when to set off, so they wait at home, not on the bench." | Play the text part of the backup video. On 17 Dec the gateway took the text at once and it reached the phone, but delivery depends on the network. |
| 4. Network cut (2 min) | DevTools on the board: Network, then Offline. The board shows "Offline since ...". Take a **New walk-in**: it gets a desk code from `B-901`. Join a second patient by USSD from the phone, then cancel it from the phone (dial again, choose `2` for Twɛn, `2` for Check my ticket, then `1` to cancel), while the board, still offline, checks that patient in. Back online: the walk-in reaches the cloud, and the check-in shows under "Couldn't apply after the outage", because the patient had cancelled first. | "The clinic's internet drops. The desk keeps working, nothing is lost or done twice, and a clash is shown to staff, not hidden." | Play the offline part of the backup video. |
| 5. Close (30 s) | Back to the slides. | "In the lab, 32,550 staff taps through four kinds of network fault: none lost, none applied twice, and all 128 clashes shown." | None |

## Fallbacks

- **The phone has no signal, or the shared code is down:** use the kit's web simulator to show the menus. It answers like a phone but saves nothing, so a ticket made there will not appear on the board.
- **A ticket is needed without the phone:** on the fallback laptop, with the secret from `deploy/.env` set in the terminal beforehand and never typed on screen:

  ```bash
  export TWEN_URL=https://34.155.161.246.sslip.io/api PHONE=<team phone>
  scripts/ussd.sh demo1 ""; scripts/ussd.sh demo1 "1"; scripts/ussd.sh demo1 "1*4"
  ```

  Use only the team's own numbers for `PHONE`: the worker texts it.
- **The VM is down:** play the backup video, and say what it shows.

## Backup recording

One full run from the practice on 17 Dec, recorded on the phone (the USSD screens and the text) and on the laptop (the board, including the offline step). Put the file in the team's Drive folder for the final, next to the slides, and have it on the fallback laptop's desktop. It is not committed here: a video is too large for the repo.
