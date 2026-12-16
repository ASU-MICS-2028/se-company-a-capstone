---
title: Two laptops no longer call the same patient, and the leave-home time says "tomorrow"
date: 2026-12-16
owner: Kobina Opei Jr.
contributors: Eric Sunu (found the three issues, 10 Dec)
issue: "#10"
pr: "#<PR number, once open>"
ai_used: yes
---

# Two laptops no longer call the same patient, and the leave-home time says "tomorrow"

## What changed

Eric's three notes on #10 (10 Dec comment), all in the frontend:

1. **Call next on two laptops.** Online, "Call next patient" now lets the cloud choose (`call-next`), so two laptops tapping together call two patients. The message names whom the cloud called, which may differ from the board's guess. If another laptop called the last patient, it says so. Offline, nothing changes: the board's pick is replayed with `/tickets/{id}/call`. If the connection drops during an online tap, the tap becomes a call of the board's pick and waits like any offline tap.
2. **Leave-home time on another day.** The patient's ticket shows "Tomorrow" (or "On Wed 2 Dec") under the leave-home time, and after the "Expected at the desk" range, when that time is on a later day. Days are counted in Accra time, not the phone's.
3. **Front desk laptop.** Once "This is the front desk" is ticked, the board says to keep that laptop plugged in and awake, because if it sleeps for two minutes the cloud holds every "come now" text.

## Why

[Eric's comment on #10](https://github.com/ASU-MICS-2028/se-company-a-capstone/issues/10), 10 Dec. Decision: [Online, "Call next" lets the cloud choose](../decisions/2026-12-16-online-call-next-lets-the-cloud-choose.md).

## Who did what

| Person | Part |
|---|---|
| Eric Sunu | Found and described the three issues |
| Kobina Opei Jr. | Asked for the fixes, reviews the PR |

## AI use

| Part of the change | Tool | What the AI did |
|---|---|---|
| Call next fix | Claude Code | Read Eric's note and the backend's `call-next` lock, wrote the online/offline split in `commands.ts`, `sync.ts` and `QueuePage.tsx`, and the decision file |
| Leave-home day | Claude Code | Wrote `dayWord` in `lib/format.ts` and the "Tomorrow" line on the ticket page |
| Front desk note | Claude Code | Wrote the "keep this laptop plugged in and awake" line |
| Tests | Claude Code | Wrote 15 new tests (two laptops at once, the old bug reproduced, nobody left, connection drop, day words across midnight and month end, ticket page) and ran type check, lint, build and all unit tests |

## How to check it

```
cd frontend
npm ci
npx tsc -b && npx eslint . && npx vitest run
```

`src/offline/__tests__/callNext.test.ts` shows two boards on one cloud: with the fix they call two patients, the old way calls one. To see "Tomorrow" in the browser, run `npm run dev`, set the computer's clock to 23:59, join at `/join` with "Under 15 min", and look at the ticket.
