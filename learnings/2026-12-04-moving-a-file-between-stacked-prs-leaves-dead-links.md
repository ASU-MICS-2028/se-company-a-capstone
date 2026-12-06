---
date: 2026-12-04
title: Moving a file between stacked pull requests leaves dead links, and our checks don't see them
owner: Eric Sunu
tags: [process, docs]
issue: "#47"
---

# Moving a file between stacked pull requests leaves dead links, and our checks don't see them

## What happened

The clinic-first decision was written in #70, but #62 merges first and linked to it. Until #70 merged, #62 had six links to files it didn't have. Joseph found them by reading, on #62 and on #80. `python3 scripts/index.py --check` passed the whole time, because it checks front matter, not links.

## What we learned

- A link is only safe if the file exists in the same pull request, or already on `main`.
- When one pull request depends on another, put shared files in the one that merges first.
- A short script that resolves every relative link in the changed `.md` files finds them in a second. Ours found 0 broken on #62 after the move, and 3 on #70 (all to the moved file, fine once #62 merges).

## What to do

- Before pushing a docs change, check its relative links, not only `index.py --check`.
- If a needed file lives in another open pull request, write its name as plain text, or link the pull request instead.
