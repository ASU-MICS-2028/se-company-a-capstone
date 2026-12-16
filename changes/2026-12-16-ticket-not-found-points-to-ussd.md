---
title: The "can't find this ticket" page gives the USSD code
date: 2026-12-16
owner: Joseph
contributors: Liza (proposal)
issue: "#6"
pr: "#<PR number, once open>"
ai_used: yes
---

# The "can't find this ticket" page gives the USSD code

## What changed

The page used to say "Check the link in your text message, or dial the USSD code and choose Check my ticket". None of our texts carries a link, and the page never said which code to dial. It now says: "To find it again, dial \*920\*260# and choose 2, Check my ticket." \*920\*260# is the class's shared demo code; a real clinic would have its own.

## Why

Proposal 2(a) in [accessibility proposals](../docs/ux/accessibility-proposals.md). The team agreed it on 16 Dec. The "already in the queue" message from the API is unchanged; it already names Check my ticket.

## Who did what

| Person | Part |
|---|---|
| Liza | Found the problem and proposed the wording |
| Joseph | Made the change |

## AI use

| Part of the change | Tool | What the AI did |
|---|---|---|
| Page wording and the test | Claude Code | Made the edit, added two checks to the existing test, ran vitest, tsc and eslint |
| This note | Claude Code | Drafted it |
