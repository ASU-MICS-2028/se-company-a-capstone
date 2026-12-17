---
title: Text patients when their expected time moves by 15 minutes or more
date: 2026-12-03
status: superseded by 2026-12-17-no-update-texts-for-now.md
deciders: Liza Aikins (Requirements and UX lead)
issue: "#5"
ai_used: yes
---

# Text patients when their expected time moves by 15 minutes or more

**Superseded on 17 Dec:** update texts were not built; the "come now" text is the only text. See [2026-12-17-no-update-texts-for-now.md](2026-12-17-no-update-texts-for-now.md).

## Context

The proposal's use case (§4, step 4) has fewer clinicians come on duty, and Twɛn texts the patient a new estimate. The [scope cut](2026-11-23-cut-scope-to-fit-milestone-2.md) lists only the "come now" text and does not mention update texts, so the first requirements draft (PR #86) left them out.

A patient who planned their morning around one time and finds out at the clinic that it moved has lost the time Twɛn is meant to save (F2, F10).

The expected time is recomputed many times a minute, in whole minutes, from the mean of recent consultations ([predictor interface](../docs/architecture/predictor-interface.md)). It shifts by a minute or two after almost every patient is seen. A text on every change would mean 20 to 40 texts for a patient who waits two hours.

## Decision

- Send an update text with the new time range whenever a waiting patient's expected start moves by **15 minutes or more**, earlier or later, compared with the time in the last message they got. Any cause counts: fewer staff, slow consultations, a priority patient moved ahead, cancellations.
- No limit on the number of update texts, but none after the "come now" text, and none while texts are held during an offline replay (FR24).
- It is a **Should** (FR31, US15): built 11–14 Dec, after the Musts work.
- It uses the same outbox table and worker as the "come now" text, with its own idempotency key. No new API route.

15 minutes matches the accuracy measure we already report (share of waits within ±15 minutes).

## Options we rejected

- **Leave update texts out (the first draft):** patients would only see a new time if they checked by USSD or the web page, and most won't.
- **Text on every change:** 20 to 40 texts per patient. People stop reading them, and may then miss the "come now" text.
- **Only when staff change the number on duty:** misses slow consultations and emergencies, which move the time just as much.
- **A 10-minute threshold:** more texts for little gain, given the range is already ±25% wide.
- **Make it a Must:** the 10 Dec demo already depends on the offline board and the "come now" text.

## Consequences

- The backend owner (#8) needs to store the last time each patient was told, compare it after each recompute, and queue a text when it moves 15 minutes or more. The test plan (#11) needs tests for: under 15 minutes (no text), 15 or more either way (one text), after "come now" (no text), and during replay (held).
- A delivery report for an update text must not set "Text failed" on the board, which is about the "come now" text. The backend owner decides how to keep them apart.
- SMS cost goes up. The sandbox is free; the budget (#89) should count roughly 0 to 3 extra texts per patient.
- The paper can report how many update texts a simulated day sends.

## AI use

Claude Code drafted this file and estimated the number of texts from the predictor interface. Liza chose to keep the texts, the Should priority and the 15-minute rule.
