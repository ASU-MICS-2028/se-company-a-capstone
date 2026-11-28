---
title: The M/M/c baseline gives the 25th to 75th percentile wait, and uses the place in line when the clinic is overloaded
date: 2026-11-28
status: proposed
deciders: Henry Kofi Brandoh
issue: "#9"
ai_used: yes
---

# The M/M/c baseline gives the 25th to 75th percentile wait, and uses the place in line when the clinic is overloaded

## Context

The [predictor interface](https://github.com/ASU-MICS-2028/se-company-a-capstone/pull/56) says every adapter returns a wait range, and it defines the naive adapter's range (±25%). It leaves the M/M/c range open. The offline evaluation in #9 needs one now, and Eric's M/M/c adapter in #51 should give the same answers, so the paper compares one thing.

The usual M/M/c formula (Erlang C) only works when patients arrive more slowly than the doctors can see them. In our simulated clinic, that is false in every dawn hour (about 100 arrivals an hour against about 60 consultations an hour with 5 doctors).

## Decision

Inputs: c = `staff_on_duty`, arrival rate λ = `arrival_rate_per_hour` ÷ 60, service rate μ = 1 ÷ `mean_service_minutes`.

- **If λ < cμ (the doctors keep up):** use steady-state Erlang C. The chance of waiting more than t minutes is C · e^(−(cμ − λ)t). Return its 25th and 75th percentiles.
- **If λ ≥ cμ (overloaded):** there is no steady state, so use the place in line. With k = `position` − 1 people ahead: if k < c, return 0 to 0. Otherwise the wait is the time for k − c + 1 consultations to finish at rate cμ (an Erlang distribution). Return its 25th and 75th percentiles.

The low end is rounded down and the high end up, to whole minutes. Code: `intelligence/baselines.py`.

## Options we rejected

- **Steady-state Erlang C only:** it has no answer for most of the morning, when waits are longest.
- **Return the naive rule when overloaded:** then the "M/M/c" results would partly be the naive rule's results, and the comparison in the paper would be muddled.
- **The mean wait ± a fixed band:** the queueing formula already gives the full spread of waits, so a made-up band throws information away.

## Consequences

- Eric's #51 adapter should follow these rules, or we agree on a change here first.
- Steady-state M/M/c ignores the place in line, so it is weak when the queue is long but the hour is quiet. That is a known limit of the method (proposal risk 2), and we report it.

## AI use

Claude Code proposed the overloaded rule and wrote the code and this file. Henry has not yet checked it.
