---
title: A too-simple simulation makes the naive rule almost perfect, leaving nothing for a model to learn
date: 2026-11-28
owner: Henry Kofi Brandoh
tags: [intelligence, data, evaluation]
issue: "#9"
---

# A too-simple simulation makes the naive rule almost perfect, leaving nothing for a model to learn

## What happened

We scored the two baselines on 24,679 simulated patients (50 test days). The naive rule (people ahead × mean consultation ÷ doctors) was off by only 8.4 minutes on average, and 84% of its guesses were within 15 minutes. M/M/c, once it used the place in line, was off by 8.3 minutes.

## What we learned

In our first simulation, nothing surprising happens. Everyone waits at the clinic, nobody leaves, doctors never pause, and patients are seen strictly in order. Then the naive rule is almost exactly how the wait is made, so it is nearly perfect. A learned model can only beat a simple rule when the data contains effects that the rule ignores.

This is proposal risk 1 ("the model may only learn our generator") in practice: what the model can learn is decided by what we put in the simulation.

## Do this next time

- Before training a model, score the simple baselines first. If one is nearly perfect, the data is too simple.
- Add realistic effects one at a time, each based on a source or a survey answer, and record which effect the model gains from. Examples: late or missing patients who joined by phone, doctor breaks, patients called out of order.
- Report the baseline results honestly, even if a baseline wins.

## Related

- [One absent doctor makes the clinic queue grow all day](one-absent-doctor-makes-the-queue-grow-all-day.md)
- [M/M/c baseline range decision](../decisions/2026-11-28-mmc-baseline-range.md)
- [Proposal, risks](../docs/proposal/drafts/twen-clinic-queue.md)
