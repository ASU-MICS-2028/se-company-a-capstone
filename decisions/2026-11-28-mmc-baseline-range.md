---
title: The M/M/c baseline gives the 25th to 75th percentile wait, and uses the place in line when the clinic is overloaded
date: 2026-11-28
status: accepted
deciders: Henry Kofi Brandoh
issue: "#9"
ai_used: yes
---

# The M/M/c baseline gives the 25th to 75th percentile wait, and uses the place in line when the clinic is overloaded

**Accepted on 17 Dec** by Joseph Etse (Scrum Master), for the team: the code and documents on `main` follow it.

## Context

The [predictor interface](https://github.com/ASU-MICS-2028/se-company-a-capstone/pull/56) says every adapter returns a wait range, and it defines the naive adapter's range (±25%). It leaves the M/M/c range open. The offline evaluation in #9 needs one now, and Eric's M/M/c adapter in #51 should give the same answers, so the paper compares one thing.

The usual M/M/c formula (Erlang C) only works when patients arrive more slowly than the doctors can see them. In our simulated clinic, that is false in every dawn hour (about 100 arrivals an hour against about 60 consultations an hour with 5 doctors).

## Decision

Inputs: c = `staff_on_duty`, arrival rate λ = `arrival_rate_per_hour` ÷ 60, service rate μ = 1 ÷ `mean_service_minutes`.

`position` counts only people waiting, never anyone already with a doctor (`Ticket.position` in the contract), so k = `position` − 1 people are ahead.

- **If nobody is ahead (k = 0) and λ < cμ (the doctors keep up):** a doctor may be free. All c doctors are busy with chance B = Erlang B(c, λ/μ), and then the wait is one consultation at rate cμ. So the chance of waiting more than t minutes is B · e^(−cμt). Return its 25th and 75th percentiles.
- **Otherwise (anyone ahead, or overloaded):** use the place in line. With all c doctors busy, consultations end at rate cμ, and this patient starts at the (k + 1)th ending. So the wait is the time for k + 1 consultations to finish at rate cμ (an Erlang distribution). Return its 25th and 75th percentiles.

The low end is rounded down and the high end up, to whole minutes. Code: `intelligence/baselines.py`.

## Options we rejected

- **Steady-state Erlang C for the first in line** (our version until 14 Dec): Erlang C is the wait of a random newcomer, who usually finds a queue. For the first in line we know nobody is waiting, and it could tell them a longer wait than the second in line.
- **Steady-state Erlang C only:** it has no answer for most of the morning, when waits are longest.
- **Steady-state Erlang C whenever λ < cμ, even with people ahead** (our first version): it ignores the line, so after a busy morning it predicted almost no wait while the backlog was still there. On the test days that branch averaged 61 minutes of error.
- **k − c + 1 consultations, and 0 to 0 when k < c** (our first version): wrong by c patients, because `position` already leaves out the people with a doctor.
- **Return the naive rule when overloaded:** then the "M/M/c" results would partly be the naive rule's results, and the comparison in the paper would be muddled.
- **The mean wait ± a fixed band:** the queueing formula already gives the full spread of waits, so a made-up band throws information away.

## Consequences

- Eric's #51 adapter should follow these rules, or we agree on a change here first.
- With the place in line, M/M/c scores about as well as the naive rule (MAE 8.3 against 8.4 minutes) with a range a third as wide. So the paper cannot call it a weak baseline.

## History

- 2026-12-05: Fixed two errors Joseph Etse found in review of #72: the overloaded rule used k − c + 1 instead of k + 1, and the stable rule ignored people ahead. M/M/c MAE went from 33.6 to 8.3 minutes.

- 2026-12-14: Eric Sunu pointed out (issue #9) that the backend uses Erlang B for the first in line, and our baseline used Erlang C. Switched `baselines.py` to Erlang B so the paper scores the predictor the app ships. M/M/c MAE stays 8.3 minutes; "inside range" 0.549 → 0.547.

## AI use

Claude Code proposed the rule and wrote the code and this file. Its first version had two errors, which Joseph Etse found in review and Claude Code fixed on 5 Dec. Henry went through the fixed rule with the AI and can explain it: a patient with k people ahead starts at the (k + 1)th consultation ending, because `position` leaves out patients already with a doctor.
