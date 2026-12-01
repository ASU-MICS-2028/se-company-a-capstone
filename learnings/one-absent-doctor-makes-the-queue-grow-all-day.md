---
title: One absent doctor makes the clinic queue grow all day
date: 2026-11-28
owner: Henry Kofi Brandoh
tags: [intelligence, queueing, data]
issue: "#9"
---

# One absent doctor makes the clinic queue grow all day

## What happened

We simulated clinic days with about 475 patients and 5-minute consultations. With 5 doctors, the average wait was about 35 minutes. With 4 doctors it was about 85 to 100 minutes, and with 3 doctors 200 minutes or more.

## What we learned

Each doctor sees about 12 patients an hour (60 ÷ 5). So 5 doctors handle about 60 an hour, and the clinic gets about 53 an hour. That is close to full. Losing one doctor drops the capacity to 48 an hour, which is below the arrival rate. When patients arrive faster than they are seen, the queue never catches up, so the wait keeps growing until arrivals stop.

So the number of doctors on duty is probably the strongest feature for the wait-time model. It also explains why the steady-state M/M/c formula can look fine on paper but miss the real waits (see proposal risk 2).

## Do this next time

- Always report results split by doctors on duty, not only as one average.
- Test the model on days with absences, not only normal days.

## Related

- [Proposal, sections 7 and risks](../docs/proposal/drafts/twen-clinic-queue.md)
- [Plan for #9](../plans/9-intelligent-component-data-baseline-model-and-evaluation.md)
