---
title: Online, "Call next" lets the cloud choose; offline, the board's own pick is replayed
date: 2026-12-16
status: accepted
deciders: Kobina Opei Jr. (#10 owner); Eric Sunu raised it
issue: "#10"
ai_used: yes
---

# Online, "Call next" lets the cloud choose; offline, the board's own pick is replayed

**Accepted on 17 Dec** by Joseph Etse (Scrum Master), for the team: the code and documents on `main` follow it.

## Context

Since the offline board ([decision on PR #77](2026-11-30-offline-staff-board-works-from-a-local-copy-and-replays-on-reconnect.md)), every "Call next" tap sent `POST /tickets/{id}/call` with the patient the board picked from its own copy. On 10 Dec Eric found that two laptops tapping at the same moment both pick the same patient. Both get 200 (a repeat call is answered as a repeat), one patient is called, and the next one keeps waiting.

The backend's `call-next` already takes a lock on the clinic, so a second tap waits for the first and then calls the next patient.

## Decision

- **Online, with nothing waiting to send:** the board sends `call-next`. The cloud chooses. The board shows its own pick at once, then shows whom the cloud really called, and says so if nobody was left.
- **Offline, or with taps still waiting:** unchanged. The board's pick is saved and replayed with `POST /tickets/{id}/call`, so the same patient is called in the system as in the room.
- **The connection drops as an online tap is sent:** the tap becomes a call of the board's own pick, with a new key, and waits like any offline tap. A new key, because the API refuses one key for two different requests.

## Options we rejected

- **Make the backend refuse a second call of a called ticket (409):** it would turn a real repeat (a resend after a lost answer, with a different key from a reload) into an error, and it is Eric's code, open on other PRs.
- **Always use `call-next`, also on replay:** this is ablation A2 in the #92 experiment. After an outage it can call someone other than the patient staff saw called.

## Consequences

- No contract or backend change.
- One rare case is left: the connection drops just as an online `call-next` reaches the cloud, AND another laptop had called the board's pick. Then the cloud called someone else, and the replay calls the board's pick too (a repeat, so 200). Staff see both as "At desk" after the next refresh and can use Recall.
- The #92 experiment ran before this change. Its online taps used `/call`; a rerun would send them as `call-next`. Replays after an outage are unchanged.
