# Checks Claude Code re-ran on 16 Dec for the unconfirmed AI-use rows

The [AI-use log](ai-use-log.md) lists the rows whose "what a person checked" column says not yet checked, reviewed or confirmed. Most are in five of Eric's backend change files. On 4 Dec Claude Code drafted that column for Eric, in the first person ("I ran `pytest -q` … and saw 130 passed"), for him to confirm or replace. He has not yet done so, so those sentences describe checks that no person has confirmed.

Claude Code can't confirm what a person did. It can re-run the checks those rows name, on today's `main`. Doing that is **not** a check by a person, and nothing here should be copied into a change file's "what a person checked" column.

| Change file (PR) | Check named in the row | Re-run by Claude Code on 16 Dec, `main` at 05e2498 plus this branch |
|---|---|---|
| [Data model draft](../../changes/2026-11-27-data-model-draft.md) (#62) | `docs/architecture/data-model-check.sh`, 40 PASS | Ran on a fresh PostgreSQL 16 database: `--- 0 failed` |
| [Tickets, queue and state machine](../../changes/2026-11-28-tickets-queue-and-the-state-machine.md) (#70) | `pytest -q` in `backend/` | 256 passed (the suite has grown since the 108 in the row) |
| [Predicted waits](../../changes/2026-12-01-predicted-waits.md) (#82) | `pytest -q` in `backend/` | Same run: 256 passed |
| [Web join and ticket status](../../changes/2026-12-01-web-join-and-ticket-status.md) (#81) | `pytest -q` in `backend/` | Same run: 256 passed |
| [Contract v0.2.1, offline board](../../changes/2026-12-01-contract-v0-2-1-offline-board.md) (#80) | Read the contract section; Redocly lint | The rows name reading, which only Eric can confirm. The contract lint runs in CI (`api-contract`) on this PR |
| [Repository set-up](../../changes/2026-11-14-repository-setup.md) | Each owner reviews the knowledge notes for their workstream (#17) | Nothing to run: it is a reading check. #17 was closed as stale on 15 Dec |

What would close the gap: Eric confirms or rewrites his drafted sentences (only he can), and each owner says whether they reviewed their workstream's knowledge notes. Until then, the AI Use Declaration says these checks are not confirmed.
