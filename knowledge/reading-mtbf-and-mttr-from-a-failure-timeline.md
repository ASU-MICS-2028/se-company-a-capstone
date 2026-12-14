---
title: Reading MTBF and MTTR from a failure timeline
tags: [quality, availability, calculation]
source: "Lecture 18"
---

# Reading MTBF and MTTR from a failure timeline

Given a graph of a system going up and down over time:

1. **State your assumptions first.** Schools differ on whether the first uptime counts.
2. **MTBF:** average the lengths of the *up* segments between breakdowns. The course excludes the uptime before the first failure (that stretch is MTTF territory).
3. **MTTR:** average the lengths of the *down* segments, from failure until normal operation. Diagnosis time is inside it unless broken out.
4. **Availability** = MTBF / (MTBF + MTTR).

Worked example: up between failures 16→36 (20), 36→47 (11), 47→55 (8), so MTBF = 39 / 3 = 13. Repairs of 7, 4, 3 and 2 give MTTR = 16 / 4 = 4. A = 13 / 17 ≈ 0.7647, about 76.47%: poor, needs improvement.

**Repairable versus non-repairable:** for a part you replace rather than fix, only MTTF (from start to first failure) applies. A typical system runs long before its first failure, then fails more often as patches pile up.

Failure rate is λ, with reliability R = e^(−λt); repair rate is μ, with MTTR = 1/μ. The course keeps to addition and multiplication.

## Use it in the capstone

Practise this for the final interview's calculation question (it comes from a spinning wheel). Carry three decimal places and round only at the end.

## Related

- [Availability from uptime, MTBF and MTTR](availability-from-uptime-mtbf-and-mttr.md)
- [Series and parallel availability](series-and-parallel-availability.md)
