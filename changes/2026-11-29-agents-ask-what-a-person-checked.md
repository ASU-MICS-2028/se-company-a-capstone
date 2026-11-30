---
title: Assistants ask what a person checked, and no merge while it says "not yet checked"
date: 2026-11-29
owner: Joseph Etse
contributors: none
issue: "#7"
pr: "#74"
ai_used: yes
---

# Assistants ask what a person checked, and no merge while it says "not yet checked"

## What changed

AGENTS.md now tells coding assistants to:
- ask the person "What did you check?" before committing, and record their answer in the AI-use table;
- never commit "not yet checked", and never merge a PR whose table still says it.

A new test, `tests/test_ai_use_checked.py`, fails the build if any AI-use row in `changes/` ends in "not yet checked", so the check is automatic.

## Why

On 28 Nov every open team PR still said "not yet checked". The old rule told assistants to leave it until the person confirmed, but nothing prompted anyone to come back. These tables feed the paper's AI Use Declaration (CONTRIBUTING.md), so empty cells would leave it unsupported.

## Who did what

| Person | Part |
|---|---|
| Joseph Etse | Decided the rule |

## AI use

| Part of the change | Tool | What the AI did | What a person checked or changed |
|---|---|---|---|
| AGENTS.md wording, the test and this file | Claude Code | Drafted the rule from Joseph's process and wrote the test | Joseph set the rule, read the summary and ran the tests |

## How to check it

Read "Close the loop" and "Never" in AGENTS.md. Run `python3 scripts/index.py --check` and `python3 -m unittest discover -s tests`.
