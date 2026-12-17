---
title: An animation in the README shows a patient's trip through Twɛn
date: 2026-12-17
owner: Henry Kofi Brandoh
contributors: none
issue: "none (a README illustration; no issue owns it)"
pr: "#165"
ai_used: yes
---

# An animation in the README shows a patient's trip through Twɛn

## What changed

The README has a new "How it works" section with an animated illustration: a patient joins the queue, gets a wait range, waits at home, receives "come now", is checked in by the nurse and sees the doctor. The ticket number and times are made-up examples.

## Why

A reader can see what the product does before reading about the experiment. The README already had empty slots for animations.

## Who did what

| Person | Part |
|---|---|
| Henry Kofi Brandoh | Asked for it, chose what it shows, looked at the result and approved it |

## AI use

| Part of the change | Tool | What the AI did |
|---|---|---|
| Animation and the script that draws it | Claude Code | Designed and wrote both. Henry watched the animation and was happy with how it looks; Henry did not check the script |
| README section and this note | Claude Code | Wrote them. Henry did not check them before the pull request |

## How to check it

Open `docs/media/twen-story.gif`, or the README on GitHub. To redraw it on a Mac with Pillow: `python3 docs/media/twen-story.py`.
