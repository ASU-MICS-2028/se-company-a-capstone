---
title: Architecture docs catch up with the SMS worker, and four plans close
date: 2026-12-10
owner: Eric Sunu
contributors: none
issue: "#112"
pr: "#115"
ai_used: yes
---

# Architecture docs catch up with the SMS worker, and four plans close

## What changed

- **The figures match `main`** (#112). The USSD menu (PR #105) and the "come now" texts (PR #110) are drawn as built. Texts go out through **Nalo**, a second outside system; Africa's Talking is the USSD format only, and no session has gone through it yet. Delivery reports are drawn as designed, not built. Files: `docs/architecture/c4.md` (C4-1 to C4-3, the deployment table and the failure table) and, under `docs/architecture/diagrams/`, `deployment.md` (DP-1, DP-2), `sequences.md` (SD-1 notes, SD-2 redrawn from `worker.py`), `ticket-states.md` (ST-1 key, ST-2 redrawn), `use-cases.md` (UC-1), `patient-visit.md` (AD-1), `data-flow.md` (DF-1 and the phone table) and `README.md` (the built-or-designed column).
- **What the code really does, written down.** The worker texts once the earliest predicted wait is at or below the top of the travel band (no buffer), every 2 s. A refused send stays `queued` and is tried again after 30 s, 1, 2 and 4 minutes, then marked `failed`; `failed` is final. There is no SMS port with a fake adapter: `sms.py` is one module with one adapter, and the tests swap it with `monkeypatch`.
- **DP-2** is planned in #113 on the hosting decision's fallback, Azure for Students, because nobody opened an Oracle account by 30 Nov.
- **Data model:** `provider_message_id` holds Nalo's job id; the delivery report row says not built; open question 7 (deleting old keys) and 8 (30 days, per the 3 Dec decision) point to the worker's hourly clean-up in #107, and say that until #107 merges, keys and numbers stay; open question 10 is built as proposed. The check script still runs 41 checks.
- **Contract v0.2.3:** the `smsDeliveryReport` description says it is not built, because the SMS provider is Nalo. No field changed.
- **A new decision** records Joseph's choice of Nalo from PR #110, because the contract's freeze rule asks for one with each version bump: `decisions/2026-12-10-send-texts-through-nalo-and-keep-africas-talking-for-ussd.md`.
- **Plans:** #7, all six boxes ticked with links. #76, the design and Kobina's agreement ticked; its backend rules decision is now `accepted`, citing #95 and PR #102. #53, the sandbox box stays unticked with a note: it moved to #113. #8, four boxes ticked; the endpoints box stays open (two operations not built).
- **Fourteen built decisions marked accepted.** Each of Eric's decisions whose pull request Joseph approved, and whose code is on `main`, now says `status: accepted`, with one line naming the pull request and where the code follows it. The hosting decision stays proposed until the VM runs (#113).

## Why

The SMS outbox and worker merged on 9 Dec (PR #110) and sends through Nalo, not Africa's Talking. The architecture docs still drew the worker as designed and Africa's Talking as the SMS sender ([#112](https://github.com/ASU-MICS-2028/se-company-a-capstone/issues/112)). The plans for #7, #53 and #76 had work done but boxes unticked.

## Not changed, but found

- **CON02** says USSD and SMS run in the Africa's Talking sandbox only, with no real handsets. Nalo sends real texts. The requirements need updating.
- **SEC12:** the first text should say why we hold the number. Today's text has the ticket code and clinic name only.
- **The board** shows a ticket as "Texted to come" while its text is still queued for a retry; only a failed text is flagged.
- **#107** was on its own branch, not yet merged, when open questions 7 and 8 were pointed at it.

## Who did what

| Person | Part |
|---|---|
| Eric Sunu | Owns #7 and #8; asked for the catch-up and the plan reviews (#112) |
| Joseph Etse | Built the worker and chose Nalo (PR #110), which these docs now describe |

## AI use

| Part of the change | Tool | What the AI did |
|---|---|---|
| Figures, keys, data model, contract description, plans, the Nalo decision record and this file | Claude Code | Read `worker.py`, `sms.py`, migration `0004`, the tests and the board's status words, then rewrote each figure and table to match them. Compared `app.openapi()` with the contract for plan 8. Rendered every touched figure, linted the contract, ran ruff, pytest and the data model check. Eric has not yet read the result |
| The fourteen `accepted` lines in `decisions/` | Claude Code | Found the pull request that added each decision with GitHub's commit-to-pull-request lookup, confirmed the file is in that pull request and who approved it, and checked the named code on `main` before writing each line. A first pass named the wrong pull request for seven files (the first merge after the commit, not the pull request that held it); fixed in the next commit |

## How to check it

From the repo root:

```bash
pnpm --package=@redocly/cli@1.25.0 dlx redocly lint docs/architecture/openapi.yaml
PUPPETEER_EXECUTABLE_PATH="/Applications/Google Chrome.app/Contents/MacOS/Google Chrome" pnpm dlx @mermaid-js/mermaid-cli@12.2.0 -i docs/architecture/c4.md -o /tmp/c4.md
python3 scripts/index.py --check && python3 -m unittest discover -s tests
```

Redocly says the file is valid. The Mermaid CLI writes one SVG per figure and none contains a syntax error message; repeat it for each changed file under `docs/architecture/diagrams/`. From `backend/`, with PostgreSQL running, `pytest -q` passes, and `sh ../docs/architecture/data-model-check.sh` (with `DATABASE_URL` set as in the data model) prints 41 PASS lines and `--- 0 failed`.
