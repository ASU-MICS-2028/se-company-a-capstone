---
title: Masked phone numbers are read out as stars
date: 2026-12-16
owner: Liza Aikins
tags: [ux, accessibility, screen-reader]
issue: "#6"
---

# Masked phone numbers are read out as stars

## What happened

While writing the screen-reader notes for the hi-fi screens (#6), we went through the ticket page in the order a screen reader reads it. The line "Texts go to +233 24\*\*\*\*\*11" hides most of the number for privacy (NFR18). A screen reader reads the symbols one by one: "plus 2 3 3 2 4 star star star star star 1 1".

## What we learned

- Something that looks tidy on screen can sound like noise when read aloud. Masking is a visual idea.
- You only find this by walking through the screen as a listener would, item by item, not by looking at it.
- The same masked number appears on the staff board, so staff with a screen reader hear it too.

## Do this next time

- Give a masked value a spoken name that says what it means, for example "number ending 11", and keep the stars for sighted users.
- Write the screen-reader order for a screen before building it, not after.

## Related

- [Twɛn accessibility and inclusion](../docs/ux/accessibility.md)
- [Designing for screen-reader users](../knowledge/designing-for-screen-reader-users.md)
