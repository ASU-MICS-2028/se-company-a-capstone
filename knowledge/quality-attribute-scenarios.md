---
title: Quality attribute scenarios
tags: [quality, requirements, non-functional]
source: "Lecture 17"
---

# Quality attribute scenarios

A quality requirement such as "the system must be available" is not testable. Write it as a **scenario** that is measurable, testable and repeatable, with four parts:

| Part | Meaning | Availability example |
|---|---|---|
| **Stimulus** | What happens: its source (hardware or software fault, including an attack), type, value (how many servers), timing | The clinic's internet drops for 20 minutes |
| **Context** | The state the system is in | A normal clinic morning, 30 tickets waiting |
| **Response** | What the system does | The board keeps working offline and syncs on reconnect |
| **Metric** | How we measure it | No action lost; outbox empty within 60 s |

The stimulus can also be a warning sign before an actual failure. **Tactics** for availability include hardware and software redundancy, cloud availability zones, voting, retry and failover.

Keep the three attributes apart: **availability** is being up and reachable when needed; **performance** is responding fast enough at a given moment; **reliability** is working correctly and consistently over time.

## Use it in the capstone

The offline board experiment's hypotheses (H1 to H5) are written exactly this way: a network-cut stimulus, a clinic context, a response and a pass metric.

## Related

- [Quality attributes are non-functional requirements](quality-attributes-are-non-functional-requirements.md)
- [Performance versus reliability](performance-versus-reliability.md)
- [Availability from uptime, MTBF and MTTR](availability-from-uptime-mtbf-and-mttr.md)
