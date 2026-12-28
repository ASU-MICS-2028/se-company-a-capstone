---
title: Removed knowledge notes drawn from a copyrighted poster and the instructor's dissertation
date: 2026-12-28
owner: Joseph Etse
contributors: none
issue: "none"
pr: "#<PR number, once open>"
ai_used: yes
---

# Removed knowledge notes drawn from a copyrighted poster and the instructor's dissertation

## What changed

Eleven notes are gone from `knowledge/`:

- Five drawn from the ByteByteGo "System Design Blueprint" poster: API gateway, caching strategies and eviction, database sharding and replication, message queues and pub/sub, and the blueprint summary.
- Six drawn from the instructor's MSc dissertation: the dissertation summary, critical section ground rules, deadlock, evolutionary vs throwaway prototyping, monitors, and the readers-writers problem.

`heuristic-evaluation.md` keeps its Harte et al. and Nielsen content but no longer cites the dissertation. The deadlock links in `docs/architecture/data-model.md` and `docs/architecture/diagrams/sequences.md` are gone; the sentences around them still explain the lock order. The bot rebuilds `knowledge/index.md` after merge.

## Why

The poster is someone else's copyrighted work, and the dissertation is the instructor's own project. Neither belongs in a public repo.

## Who did what

| Person | Part |
|---|---|
| Joseph Etse | Asked for the removal |

## AI use

| Part of the change | Tool | What the AI did |
|---|---|---|
| Finding and removing the notes | Claude Code | Found every note sourced from the poster or the dissertation, removed them, and cut the links that pointed at them |

## How to check it

`grep -rniE 'dissertation|bytebytego' --exclude-dir=.git .` finds nothing outside this file, and `python3 scripts/index.py --check` passes once the bot has rebuilt the index.
