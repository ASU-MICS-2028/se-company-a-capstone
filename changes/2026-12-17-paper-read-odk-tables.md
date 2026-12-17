---
title: "Paper: ODK Tables read in full"
date: 2026-12-17
owner: Joseph Etse
contributors: none
issue: "#13"
pr: "#<PR number, once open>"
ai_used: yes
---

# Paper: ODK Tables read in full

## What changed

The Background sentence on ODK Tables (Brunette et al. 2013) now says what the paper does, from the full text rather than a search snippet: it keeps field workers' Android phones in step with a server, finds conflicts one table row at a time and leaves the phone's user to settle them, and its evaluation times the sync without giving conflict or duplicate rates. The checklist item is ticked with the sections read. The PDF is rebuilt (9 pages).

## Why

`paper/CHECKLIST.md` asked for the paper to be read before submission, because the old sentence rested on a search snippet ([plan 13](../plans/13-acm-paper-template-outline-and-related-work.md)).

## Who did what

| Person | Part |
|---|---|
| Joseph Etse | Asked for the reading; owns the paper |

## AI use

| Part of the change | Tool | What the AI did |
|---|---|---|
| Reading ODK Tables | Claude Code | Downloaded the authors' copy from odk-x.org and read sections 5.2.1 (conflict resolution) and 6 (performance) |
| The sentence, checklist line and this note | Claude Code | Rewrote the sentence from those sections and wrote the rest |

## How to check it

Open the authors' copy at https://odk-x.org/assets/files/dev-final34.pdf. Section 5.2.1 says conflict detection is per row and resolution is manual, on the client. Section 6 reports run times only. Then read the "closest, ODK Tables" sentence in `paper/main.pdf`, Background.
