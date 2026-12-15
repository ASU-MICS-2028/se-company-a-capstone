---
title: A learned model's big win on simulated days mostly measures what we put in the generator
date: 2026-12-15
owner: Henry Kofi Brandoh
tags: [intelligence, data, evaluation]
issue: "#9"
---

# A learned model's big win on simulated days mostly measures what we put in the generator

## What happened

After we added phone joiners, no-shows, doctor breaks and priority moves to the clinic simulation, the gradient-boosting model cut the naive rule's error by 66% (MAE 34.2 to 11.8 minutes). On a real call-centre queue, the same kind of model cut it by 25% (0.87 to 0.65 minutes).

Even on the first, simple simulation the model halved naive's error. A check showed why: the generator's consultations always average 5 minutes, and the model learnt that constant. Naive given the true 5 minutes beat the model (3.50 against 3.8 minutes).

## What we learned

A model trained and tested on our own generator learns the generator's rules, including the ones we picked for convenience. Its win there tells us how much structure we put in, not how it will do in a clinic. A real dataset, even from another kind of queue, gives a more honest size of gain, and that size (about 25%) matches published studies.

## Do this next time

- Before trusting a win, ask what the model could know that a baseline can't. If the answer is "a constant we set", feed that constant to the baseline and compare again.
- Always test on at least one real dataset, even a non-health one, and report both numbers side by side.
- Change one assumption at a time and report how the errors move (a sensitivity table).

## Related

- [A simple simulation makes the naive rule almost perfect](a-simple-simulation-makes-the-naive-rule-almost-perfect.md)
- [Real-data check decision](../decisions/2026-12-15-check-the-models-on-real-call-centre-data.md)
- [Results notes](../intelligence/RESULTS.md)
