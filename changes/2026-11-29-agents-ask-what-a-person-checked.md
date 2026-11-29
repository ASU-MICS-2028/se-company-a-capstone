---
title: Assistants ask what a person checked, and no merge while it says "not yet checked"
date: 2026-11-29
owner: Joseph Etse
contributors: none
issue: "#7"
pr: "#<PR number, once open>"
ai_used: yes
---

# Assistants ask what a person checked, and no merge while it says "not yet checked"

## What changed

AGENTS.md now tells coding assistants to:
- ask the person what they personally ran, read or changed, and record that answer in the AI-use table;
- if the person hasn't checked yet, write "not yet checked" and ask them to post a PR comment saying what they checked, which whoever merges copies into the table;
- never merge a PR whose table still says "not yet checked".

## Why

On 28 Nov every open team PR still said "not yet checked". The old rule told assistants to leave it until the person confirmed, but nothing prompted anyone to come back. These tables feed the paper's AI Use Declaration (CONTRIBUTING.md), so empty cells would leave it unsupported.

## Who did what

| Person | Part |
|---|---|
| Joseph Etse | Decided the rule |

## AI use

| Part of the change | Tool | What the AI did | What a person checked or changed |
|---|---|---|---|
| AGENTS.md wording and this file | Claude Code | Drafted the new rule from Joseph's process | not yet checked |

## How to check it

Read "Close the loop" and "Never" in AGENTS.md. Run `python3 scripts/index.py --check` and `python3 -m unittest discover -s tests`.
