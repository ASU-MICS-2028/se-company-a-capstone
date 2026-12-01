---
title: Accepted the scope decision, with the offline staff board back in Must
date: 2026-11-29
owner: Joseph Etse
contributors: none
issue: "#7"
pr: "#73"
ai_used: yes
---

# Accepted the scope decision, with the offline staff board back in Must

## What changed

- [The scope decision](../decisions/2026-11-23-cut-scope-to-fit-milestone-2.md) is now **accepted**.
- The **offline staff board** (local storage, merging tickets after an outage) moved from Should back to **Must**. Sprint 3 and the frontend consequence now include it.
- The rest of the scope is unchanged.

## Why

The 27 Nov review step in the decision. The survey found that staff face power or internet outages every week (finding F11, PR #69), so a board that stops during an outage fails the clinic.

## Who did what

| Person | Part |
|---|---|
| Joseph Etse | Accepted the scope and decided to move the offline board up |

## AI use

| Part of the change | Tool | What the AI did | What a person checked or changed |
|---|---|---|---|
| Decision edit and this file | Claude Code | Applied Joseph's decision to the decision file and wrote this record | Joseph read the assistant's summary and ran the tests |

## How to check it

Read the Must rows of the decision table: the offline staff board is there, and the Should list no longer has it. Then run `python3 scripts/index.py --check` and `python3 -m unittest discover -s tests`.
