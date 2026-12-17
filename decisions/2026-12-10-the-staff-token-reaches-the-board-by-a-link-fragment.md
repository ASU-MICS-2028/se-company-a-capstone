---
title: The staff token reaches the board by a link fragment, never by the bundle
date: 2026-12-10
status: accepted
deciders: Eric Sunu (backend owner, #8), for Kobina Opei Jr. (frontend owner, #10) to confirm
issue: "#113"
ai_used: yes
---

# The staff token reaches the board by a link fragment, never by the bundle

**Accepted on 17 Dec** by Joseph Etse (Scrum Master), for the team: the code and documents on `main` follow it.

## Context

Every staff write needs a staff token (`Authorization: Bearer ...`). Login is out of scope for now ([#91](https://github.com/ASU-MICS-2028/se-company-a-capstone/issues/91) would add it), so `python -m app.seed` makes a token and prints it once.

On a laptop, `scripts/demo.sh` writes the token into `frontend/.env.local` as `VITE_STAFF_TOKEN`. Vite copies every `VITE_` variable into the built JavaScript. That is fine on localhost, but the final demo (18 Dec) runs on a public VM ([#113](https://github.com/ASU-MICS-2028/se-company-a-capstone/issues/113)). A token in the bundle would be readable by anyone who opens the patient page and looks at its JavaScript, so anyone could call patients, mark them missed or cancel their tickets.

`frontend/src/api/client.ts` already reads the token from `localStorage['twen-staff-token']` first. So the token only has to reach each laptop's storage once, without passing through the bundle or the server's logs.

## Decision

Staff open the board once per laptop with the token in the URL's fragment: `https://<domain>/staff#token=<token>`.

When the app starts, `saveTokenFromLink()` in `client.ts` saves the token to `localStorage` and removes the fragment from the address bar with `history.replaceState`. From then on, the board sends the saved token with every staff call.

A browser never sends the fragment (the part after `#`) to the server. So the token does not reach Caddy, uvicorn or any log on the way in. The deploy build sets `VITE_STAFF_TOKEN` to empty, and `.dockerignore` keeps `.env` files out of the image, so no token is built in.

## Options we rejected

- **Bake the token into the bundle (`VITE_STAFF_TOKEN`), as on localhost:** anyone could read it from the public JavaScript.
- **A login screen ([#91](https://github.com/ASU-MICS-2028/se-company-a-capstone/issues/91)):** the right long-term answer, but it needs a password store, sessions and a new screen. That is too much before 18 Dec.
- **Paste the token into the browser's DevTools console (`localStorage.setItem(...)`):** it works, but a nurse would have to type code into a developer tool. One typo and the board fails with no clear reason.
- **A query string (`?token=`):** the browser sends it to the server, so it would land in access logs and in the `Referer` header.

## Consequences

- Whoever holds the link holds the token. Send it to each person directly, never to a group chat, an issue or a slide.
- The laptop's browser history may keep the first address, with the token in it. That laptop already stores the token, so the extra risk is small. Clear the history entry if the laptop is shared.
- Each laptop can get its own staff user (`staff-eric`, `staff-desk` and so on), so the log says who did what.
- Clearing the browser's site data removes the token. Open the link again to restore it.
- When [#91](https://github.com/ASU-MICS-2028/se-company-a-capstone/issues/91) adds login, the login screen writes the same `localStorage` key, and this link can be retired.
- The change is one function in `client.ts` with three unit tests in `frontend/src/api/__tests__/token-link.test.ts`. Kobina owns the frontend, so he confirms it.

## AI use

Claude Code wrote the function, its tests and this record from the brief in Eric's session, which named the approach and the options above. It checked the change on the deploy stack: the board opened from a `#token=` link saved the token, removed the fragment and called the next patient, and the token did not appear in the built files. Eric and Kobina have not yet read this file.
