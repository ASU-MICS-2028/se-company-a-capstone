---
title: The README shows the USSD screens for joining the queue
date: 2026-12-17
owner: Joseph Etse
contributors: none
issue: "none (a README and slide illustration; no issue owns it)"
pr: "#<PR number, once open>"
ai_used: yes
---

# The README shows the USSD screens for joining the queue

## What changed

`docs/media/ussd-join.gif` is a six-step animation of joining by USSD: dial `*920*260#`, choose Twɛn (2), join the queue (1), pick a travel time (3, 30 to 60 min), get a ticket and a time, then one "come now" text. It sits under "How it works" in the README, after the story animation. The same file can go on the slides.

## Why

The story animation shows Ama's day but not the real menu. People at the talk will ask what the USSD screens look like, and the live demo depends on the network. The menu text, the ticket screen and the SMS were made by the real code on the VM, so they match what a phone shows. The ticket B-015 and its times are an example.

## Who did what

| Person | Part |
|---|---|
| Joseph Etse | Asked for the animation, chose the steps, checked the frames |

## AI use

| Part of the change | Tool | What the AI did |
|---|---|---|
| `docs/media/ussd-join.gif` | Claude Code | Wrote the Python (Pillow) script that draws the frames, got the screen text from the real USSD code on the VM, and checked the frames |
| README lines and this note | Claude Code | Drafted the alt text and this note |

## How to check it

Open the README on GitHub and look under "How it works": the animation plays through six steps. Dial `*920*260#` on a phone and compare the menus.
