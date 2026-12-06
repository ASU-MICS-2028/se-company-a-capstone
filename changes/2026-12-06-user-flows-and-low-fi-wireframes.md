---
title: User flows and the remaining low-fi wireframes
date: 2026-12-06
owner: Liza Aikins
contributors: Joseph Etse (drew the first seven wireframes and the wireframe kit in Figma)
issue: "#6"
pr: "#<PR number, once open>"
ai_used: yes
---

# User flows and the remaining low-fi wireframes

## What changed

- **`docs/ux/user-flows.md`:** nine user flows, one per core story (USSD join, web join, "come now" to the desk, walk-in, check in and call next, a patient who isn't there, move ahead, internet outage, staff sign-in). Each has a Mermaid diagram, its persona, story and scenario, what can go wrong, and whether Kobina has built it. Built flows use the code's own wording.
- **Figma, page "03 Develop · low-fi wireframes":** eight wireframes added next to Joseph's seven, using his kit and the "Nyansapo brand" variables: the USSD menu (seven screens, each within 160 characters, as one section), four ticket states (your turn, seen, missed, cancelled), staff sign-in, "Today's service" (prescriber away) and the mark-missed confirm. A reusable `wf/USSD screen` component was added to the kit.
- **`docs/ux/low-fi-wireframes.md` and `docs/ux/wireframes/`:** all fifteen wireframes exported as images, each with what it shows, whether it is built, its flow and who drew it, plus the changes the hi-fi design should make (drop the Twi choices; leave-home time on USSD).
- The #6 plan has the user-flows box ticked and a log line.

## Why

#6 needs a user flow for each core story and low-fi wireframes before the hi-fi design. Kobina built the screens first, so the wireframes follow the code, and the screens with no code (USSD, sign-in, prescriber away) are designed from the requirements.

## Who did what

| Person | Part |
|---|---|
| Liza Aikins | Decided the approach (designs follow the built screens' content), reviewed the flows, chose to add only the missing wireframes |
| Joseph Etse | Drew the first seven wireframes and the wireframe kit in Figma |

## AI use

| Part of the change | Tool | What the AI did |
|---|---|---|
| User flows | Claude Code | Read Kobina's screens and the contract, drafted the nine flows and checked every Mermaid diagram renders with the Mermaid CLI |
| Figma wireframes | Claude Code (Figma connector) | Drew the eight new wireframes in the team file with Joseph's kit and the brand variables, added the `wf/USSD screen` component, counted each USSD screen's characters, and checked each frame by screenshot |
| Wireframe page and images | Claude Code | Exported the fifteen frames from Figma and wrote `low-fi-wireframes.md` |

## How to check it

- Open `docs/ux/user-flows.md` on GitHub and check the nine diagrams draw.
- Open `docs/ux/low-fi-wireframes.md` and compare it with the Figma page.
- Run `python3 scripts/index.py --check` and `python3 -m unittest discover -s tests`. Both pass.
