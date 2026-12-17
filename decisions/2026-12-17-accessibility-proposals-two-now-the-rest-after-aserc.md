---
title: Accessibility proposals - two fixes now, the rest after ASERC
date: 2026-12-17
status: accepted
deciders: Liza Aikins (UX), Kobina Opei Jr. (frontend)
issue: "#6"
ai_used: yes
---

# Accessibility proposals - two fixes now, the rest after ASERC

## Context

On 16 Dec Liza made five [accessibility proposals](../docs/ux/accessibility-proposals.md) (PR #147). They came out of the screen-reader notes for the hi-fi screens and the [accessibility list](../docs/ux/accessibility.md). ASERC is on 17 and 18 Dec, so only small, safe changes could still go in. Kobina answered on #147 for the frontend.

## Decision

| # | Proposal | Outcome |
|---|---|---|
| 1 | Masked numbers get a spoken name ("number ending 11") | **Done now.** Merged in #149 and #150. Part of ACC05 |
| 2a | Pages say how to get back to a ticket: "dial \*920\*260# and choose 2" | **Done now.** Merged. Part of ACC06 |
| 2b | "Open my ticket" button on the join page | **After ASERC.** ACC11, Won't (this term) |
| 3 | A− / A+ text size button | **After ASERC.** ACC12, Won't (this term) |
| 4 | Telling a deaf patient on a button phone it's their turn | **After ASERC.** ACC13, Won't (this term). The paper names it as a known gap |
| 5 | Voice call that reads "come now" in Twi | **Future work.** Not a requirement: Twi is Won't ([English only](2026-12-03-english-only-twi-is-a-future-feature.md)) |

## Options we rejected

- **Build 2b, 3 and 4 before ASERC:** each adds new behaviour, and #4 needs a team choice between a text and a screen. There was no time left to build and test them safely.
- **Drop 2b, 3 and 4:** they meet real needs we found (interrupted patients, low vision, deaf patients). Recording them as Won't (this term) keeps them in the requirements, so they aren't forgotten.

## Consequences

- The requirements matrix gets ACC11–ACC13 as Won't. Like UST05, they are not counted in the totals.
- `docs/ux/accessibility.md` marks 1 and 2a as built, and lists 2b, 3 and 4 under "Still missing" with these IDs.
- The paper (#13) should name the deaf-patient gap. That is Joseph's section, so we ask on #13 rather than edit it.

## AI use

Claude Code (Claude Opus 5.5) drafted this record from Kobina's reply on #147 and checked that #149 and #150 are on `main`. Liza checked the outcomes against Kobina's reply.
