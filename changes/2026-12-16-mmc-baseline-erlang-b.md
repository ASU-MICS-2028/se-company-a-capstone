---
title: The M/M/c baseline uses Erlang B for the first in line, like the backend
date: 2026-12-16
owner: Henry Kofi Brandoh
contributors: Eric Sunu (found the mismatch)
issue: "#9"
pr: "#144"
ai_used: yes
---

# The M/M/c baseline uses Erlang B for the first in line, like the backend

## What changed

- `intelligence/baselines.py`: when nobody is ahead and the doctors keep up, M/M/c now uses Erlang B with rate cμ, not steady-state Erlang C with rate cμ − λ.
- Tests and the [M/M/c range decision](../decisions/2026-11-28-mmc-baseline-range.md) updated to match.
- No reported result changes: `intelligence/models.py`, which produces `RESULTS.md`, already used Erlang B.

## Why

Eric Sunu pointed out on [#9](https://github.com/ASU-MICS-2028/se-company-a-capstone/issues/9) that the backend uses Erlang B for the first in line and our baseline did not.

## Who did what

| Person | Part |
|---|---|
| Henry Kofi Brandoh | Owns #9 |
| Eric Sunu | Found the mismatch |

## AI use

| Part of the change | Tool | What the AI did | What a person checked or changed |
|---|---|---|---|
| Code, tests, decision update (edit of 14 Dec, author not recorded) | Claude Code | Moved the edit onto the latest main, ran the 65 tests and ruff, and compared `baselines.py` with `models.py` on 2,000 random snapshots (no differences) | Henry read the AI's explanation of why the first in line uses Erlang B. He did not run the tests or read the code; the AI ran them |
| This file | Claude Code | Drafted it | Henry did not check it |

## How to check it

```bash
cd intelligence
.venv/bin/pip install -r requirements.txt pytest ruff
.venv/bin/pytest -q                      # expect: 65 passed
.venv/bin/ruff check . --exclude .venv   # expect: All checks passed!
```
