---
title: Data model draft, with the ERD and a check script
date: 2026-11-27
owner: Eric Sunu
contributors: none
issue: "#47"
pr: "#62"
ai_used: yes
---

# Data model draft, with the ERD and a check script

## What changed

- **`docs/architecture/data-model.md`** (new) has:
  - the eight PostgreSQL tables, each with a reason for being there: `clinics`, `staff_users`, `service_status` (a Should), `ticket_counters`, `tickets`, `events`, `sms_outbox` and `idempotency_keys`
  - a Mermaid ERD
  - how the database enforces each queue rule
  - a map from every contract field to a column, or to how it is derived
  - twelve open questions, each with a proposed answer or a decision
- **`docs/architecture/data-model-check.sh`** (new) loads the doc's SQL into PostgreSQL 16 and runs 40 checks, including two-session races.
- A decision: each clinic's events take their `seq` from a counter row, so a higher seq never commits before a lower one.
- A learning about `call-next`: a plain lock already prevents calling a patient twice, and `SKIP LOCKED` can skip a patient. Its first advice (`FOR NO KEY UPDATE SKIP LOCKED`) was replaced on 1 Dec by the clinic-first decision below.
- The plan for #47.
- **After Joseph's review (1 Dec):** the lock order now takes the clinic row first, and `call-next` waits instead of using `skip locked` ([decision](../decisions/2026-12-01-every-write-locks-the-clinic-first.md), moved here from #70 on 3 Dec because this PR merges first). The check script's call-next races were rewritten to match, with their timing given slack so a slow container doesn't fail them (still 40 checks). Open question 1 is answered by #75; new questions on the offline merge (11) and on erasing an override note (12); 7 days proposed for phone retention (8). Stale pointers to #49 and to the contract being under review are fixed. #62 merges before #70.

## Why

#47 asks for the tables, keys, constraints, indexes and an ERD behind contract v0.2, so the backend (#49 onward) builds on a tested schema. It follows v0.2 as it stands in [PR #55](https://github.com/ASU-MICS-2028/se-company-a-capstone/pull/55), and will change if that review changes the contract.

## Who did what

| Person | Part |
|---|---|
| Eric Sunu | Owner. Set the stack and outbox rules this builds on (PR #57). Final check of the tables, the decisions and the open questions: drafted by Claude Code, not yet confirmed by Eric (see the AI use table) |

## AI use

| Part of the change | Tool | What the AI did | What a person checked or changed |
|---|---|---|---|
| Tables, indexes and constraints | Claude Code | Designed all eight tables from the contract and the proposed decisions. Chose: text with checks instead of enum types, the calling-order key with halfway overrides, a generated `service_day`, codes and `smsStatus` derived instead of stored, the token hash, the append-only trigger, scoped idempotency keys | Draft by Claude Code, not yet confirmed by Eric: I read the eight tables and the ERD, and I can explain why each table exists. |
| Event seq decision | Claude Code | Proposed the per-clinic counter and wrote the decision record | Draft by Claude Code, not yet confirmed by Eric: I read the event seq decision. |
| ERD, field map, open questions | Claude Code | Wrote them. The proposed answers to the ten open questions are Claude Code's | Draft by Claude Code, not yet confirmed by Eric: I read the twelve open questions, and I accept the proposed answers until the team decides otherwise. |
| Check script and learning | Claude Code | Wrote 40 checks, ran them on PostgreSQL 16 in Docker, and corrected its own wrong guess about plain `FOR UPDATE` after the test disproved it. An AI review pass then found the `FOR UPDATE` skip, a halving rule that lost precision, a phone check that blocked open question 8, and paraphrases in quotation marks; all four were fixed and retested | Draft by Claude Code, not yet confirmed by Eric: I ran `docs/architecture/data-model-check.sh` and saw 40 lines that say PASS. |
| Follow-ups from the other reviews (28 Nov) | Claude Code | Matched Joseph's reviews of #55, #56 and #57: the `recalled` event type and where a recalled ticket lands, the worker writing the ticket move and the outbox row together, one lock mode for the worker, the timeout duplicate, the 17.5-minute start-of-day default and Ghana-only web phones. Reran the 40 checks on PostgreSQL 16 in Docker: 40 passed, 0 failed | Draft by Claude Code, not yet confirmed by Eric: I read the follow-ups in the PR description. |
| Review fixes (1 Dec) | Claude Code | From Joseph's review: rewrote the lock order and call-next to take the clinic first, rewrote the check script's call-next races with slack in their timing (40 of 40, three runs in a row), answered open question 1 with #75, added questions 11 and 12, proposed 7 days for phones, fixed stale pointers | Draft by Claude Code, not yet confirmed by Eric: I read the 1 Dec section of the PR description. |
| Second review fixes (3 Dec) | Claude Code | From Joseph's second review: took in the clinic-first decision from #70, fixed every dead link (checked with a script), rewrote the `SKIP LOCKED` learning. Check script: 40 of 40 | Draft by Claude Code, not yet confirmed by Eric: I read the clinic-first decision and the rewritten learning. |
| Eric confirms or rewrites the drafted words in this column | Claude Code | At Eric's request (4 Dec), drafted the words in the last column of each row above, for him to confirm or replace. This row stays until he has | not yet checked |

## How to check it

Start PostgreSQL 16 (the version CI uses), then run the script:

```bash
docker run -d --rm --name twen-pg16 -e POSTGRES_PASSWORD=postgres -p 55432:5432 postgres:16
```

```bash
DATABASE_URL=postgresql://postgres:postgres@localhost:55432/postgres sh docs/architecture/data-model-check.sh
```

You should see `--- schema from data-model.md loaded: 8 tables`, 40 lines starting with PASS, and `--- 0 failed`. That is the result on 27 Nov, with PostgreSQL 16.16 in Docker and a psql 17 client.

To see that the checks can fail, break a rule in a copy of the doc and run the script next to it. On 27 Nov:

- Turning the phone index into a plain (not unique) index failed 3 checks.
- Turning the events primary key into a unique constraint, and removing the `actor_id` check, failed 2.

Then:

```bash
python3 scripts/index.py --check
```

```bash
python3 -m unittest discover -s tests
```

Both should pass. Paste the ERD block into [mermaid.live](https://mermaid.live) to edit the diagram, or view it rendered on GitHub.
