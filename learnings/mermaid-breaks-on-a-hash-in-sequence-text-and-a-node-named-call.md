---
date: 2026-12-06
title: Mermaid cuts a sequence label at a #, and a flowchart node can't be named call
owner: Eric Sunu
tags: [architecture, diagrams, tooling]
issue: "#85"
---

# Mermaid cuts a sequence label at a #, and a flowchart node can't be named call

## What happened

While drawing the Milestone 2 diagrams (#85), two Mermaid blocks looked fine as text but came out wrong when rendered with the Mermaid CLI (version 12.2.0).

## What we found

- **A `#` in sequence-diagram text cuts the label short.** A participant labelled `[designed, #53]` rendered as `[designed,`. Mermaid treats `#` as special in that text. Writing "issue 53" fixed it.
- **`call` is a reserved word as a flowchart node's name.** A node with the id `call` stopped the whole block with a parse error. Renaming it `callDesk` fixed it; the text shown in the box can still say "call".
- Neither shows up by reading the markdown; only rendering catches them.

## What to do

- Render every block before pushing: `pnpm dlx @mermaid-js/mermaid-cli -i <file.md> -o /tmp/<name>.svg` stops with an error when a block doesn't parse. The full command is in [the diagram list](../docs/architecture/diagrams/README.md#checking-the-diagrams).
- In Mermaid text, write "issue 52" rather than "#52", and give nodes descriptive ids rather than single common words.
