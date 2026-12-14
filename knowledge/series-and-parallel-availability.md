---
title: Series and parallel availability
tags: [quality, availability, reliability, calculation]
source: "Lecture 17; Lecture 18"
---

# Series and parallel availability

A **reliability block diagram** (RBD) shows how components depend on each other. The same formulas work for availability and reliability.

**Series** (all must work): multiply. 0.87 × 0.95 = 0.8265. With 0.95 × 0.98 × 0.89 = 0.82859, the chain is worse than its weakest part, so series never helps.

**Parallel** (any one is enough, that is, redundancy): use the failure form,
1 − (1 − A₁)(1 − A₂)…
Two parts at 0.99 and 0.98: 1 − (0.01 × 0.02) = 0.9998. The equivalent reliability form is R_A + R_B(1 − R_A) = 0.99 + 0.98 × 0.01 = 0.9998.

More parallel copies raise availability: the class example went from 90% with one server to about 99.9% with three.

**Mixed diagrams** (load balancer → replicated servers → replicated databases): solve each parallel group first, then multiply the groups in series.

## Use it in the capstone

Our board is two paths in parallel (online and offline), each a series of parts; that gives 0.9989. The shared laptop sits in series with both, which is why naive parallel (0.9993) overstates it.

## Related

- [Build redundancy into systems](build-redundancy-into-systems.md)
- [No single point of failure](no-single-point-of-failure.md)
- [Reading MTBF and MTTR from a failure timeline](reading-mtbf-and-mttr-from-a-failure-timeline.md)
