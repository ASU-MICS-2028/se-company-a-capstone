# Twɛn frontend

The staff board and the patient web page, in one React + TypeScript app built with Vite
([decision](../decisions/2026-11-16-frontend-typescript-vite.md)). Issue [#10](https://github.com/ASU-MICS-2028/se-company-a-capstone/issues/10).

## Run it

Needs Node 22 (the same as CI).

```bash
cd frontend
npm ci          # install exactly what package-lock.json says
npm run dev     # open the address it prints, usually http://localhost:5173
```

## Run it against the real backend (#18)

From the repo root, one command starts the database, the backend and this app, with a staff token:

```bash
scripts/demo.sh          # then open http://localhost:5173/staff (board) and /join (patient)
scripts/demo.sh --test   # the same, but runs the integration tests and stops
```

It needs Docker, Python 3.12 and Node 22. It writes `frontend/.env.local` (git ignores it) with
`VITE_API_BASE_URL=/api` and the token. With `VITE_API_BASE_URL` set, the app talks to the backend through the dev
server's `/api` proxy (`vite.config.ts`); without it, the app uses the mock, as before.

The integration tests are in `src/api/__tests__/backend.integration.test.ts`. They skip unless
`TWEN_API_URL` and `TWEN_STAFF_TOKEN` are set; CI sets them in the `integration` workflow.

## Checks (the same ones CI runs)

```bash
npm run lint       # ESLint
npm run typecheck  # TypeScript, no output files
npm test           # Vitest unit tests
npm run build      # production build into dist/
```

## Where things are

| Path | What |
|---|---|
| `src/styles/tokens.css` | Every colour, font and corner from the approved prototypes. Change the look here, once. |
| `src/styles/base.css` | Page basics and the keyboard focus ring |
| `src/fonts.ts` | Fonts bundled with the app (no Google Fonts call), so it works offline |
| `src/api/client.ts` | **The one place screens get data from.** The real backend when `VITE_API_BASE_URL` is set, the mock when not. |
| `src/api/http.ts` | The real backend client: the same methods as the mock, over HTTP, with errors in the same shapes |
| `src/api/mock.ts`, `src/api/mockData.ts` | An in-memory stand-in for the backend, answering the way the contract says, with made-up tickets |
| `src/api/schema.d.ts` | Types generated from `docs/architecture/openapi.yaml`. Never edit by hand: run `npm run gen:api`. |
| `src/staff/` | The staff board: the live queue screen, status words and filters |

## The API contract

The mock follows contract **v0.2** (PR #55). Until #55 is merged, `main` still has v0.1, so:

- `src/api/schema.d.ts` was generated from the v0.2 file. Don't run `npm run gen:api` on `main` before #55 merges, or you get v0.1 types back.
- The contract test (`src/api/__tests__/contract.test.ts`) checks every mock ticket against the contract's schemas. It skips itself while `main` has v0.1. To run it against another copy of the contract: `TWEN_CONTRACT=/path/to/openapi.yaml npm test`.

## Design source

Liza's hi-fi design, Direction A "Frosted clinic" (10 Dec), on page "04 Develop · hi-fi prototype" of the team's Figma file.
Colours and corners in `src/styles/tokens.css` are its "Nyansapo brand" variables: maroon #8A1C2B and white lead, gold #E0A21B second.
Finished on 16 Dec with the Unvibe house rules (see `decisions/2026-12-16-finish-direction-a-with-the-unvibe-house-rules.md`):
flat colours, no gradients, frosted glass or glow shadows, gold only on the one thing that matters on a screen.
Fonts: Jost for headings, the wordmark and the big ticket number and times; Atkinson Hyperlegible Next for the interface
and its Mono for ticket numbers in the table, times and phone numbers (made for low-vision readers, so 0/O and 1/l/I differ).
All are bundled (`src/fonts.ts`), so nothing loads from Google.
