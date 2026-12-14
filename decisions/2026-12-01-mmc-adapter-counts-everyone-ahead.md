---
title: The backend's M/M/c adapter counts everyone ahead, and uses Erlang B for the first in line
date: 2026-12-01
status: accepted
deciders: Eric Sunu (#8), building on Henry Kofi Brandoh's rule (#9) and Joseph Etse's review of PR #72
issue: "#51"
ai_used: yes
---

# The backend's M/M/c adapter counts everyone ahead, and uses Erlang B for the first in line

**Accepted on 10 Dec:** Joseph approved the pull request that added it (#82, merged), and the code on `main` follows it: the `MMc` adapter in `backend/app/predictor.py`.

## Context

Henry's [M/M/c range decision](https://github.com/ASU-MICS-2028/se-company-a-capstone/pull/72) (proposed, in PR #72) sets how the M/M/c baseline turns a queue snapshot into a wait range. The backend's adapter (#51) should give the same answers, so the paper compares one thing.

Joseph's review of #72 found two faults, by running the code:

1. **Off by c patients when overloaded.** `position` counts only patients not yet called, so with all c doctors busy and k people ahead, the patient goes in at the (k + 1)th consultation to finish, not the (k − c + 1)th. With 5 doctors, 10-minute consultations and 9 ahead, the first rule gives 6 to 13 minutes; the right answer is 15 to 24.
2. **The queue is ignored whenever the last hour was quiet.** Steady-state Erlang C never looks at position, so 40 people ahead in a quiet hour got 0 to 2 minutes.

His fix: use Erlang C only when nobody is ahead and the doctors keep up; otherwise wait for `position` consultations at rate cμ.

Building #51 on 1 Dec found a third fault in that fix. **The first in line could be told a longer wait than the second.** With one doctor, 17.5-minute consultations and 3 arrivals in the last hour, position 1 got 21 to 176 minutes and position 2 got 16 to 48. Erlang C gives the wait of an average newcomer, who usually finds a queue. But at position 1 we know nobody is waiting.

## Decision

The backend's `MMc` adapter (`backend/app/predictor.py`), with c = staff on duty, λ = arrivals in the last hour, and μ = 1 ÷ mean service time:

- **Anyone ahead, or the doctors can't keep up (λ ≥ cμ):** all c doctors are busy. The wait is the time for `position` consultations to finish at rate cμ (an Erlang distribution). This is Joseph's fix, unchanged.
- **Nobody ahead and the doctors keep up:** a doctor may be free. Given nobody is waiting, all c doctors are busy with chance B = Erlang B(c, λ/μ), and then the wait is one consultation at rate cμ. So P(wait > t) = B · e^(−cμt).

The range is the 25th to 75th percentile, the low end rounded down and the high end up.

On the example above, position 1 now gets 0 to 11 minutes, below position 2's 16 to 48. Joseph's overloaded example still gives 15 to 24, and 40 ahead in a quiet hour (3 doctors, 5-minute consultations, 20 arrivals an hour) gets 60 to 76, not 0 to 2.

## Options we rejected

- **Keep Erlang C for the first in line (Joseph's fix as written):** it breaks the rule that someone further back never gets a shorter wait, and a patient would see that on the web page.
- **Always wait for `position` consultations, even first in line:** simpler, but it says 0 to 2 minutes for the first patient when 5 doctors see one arrival an hour, where a doctor is almost surely free (0 to 0), and it never uses the arrival rate. Whether M/M/c should use the arrival rate is a question for the paper, so Henry and Joseph decide it.

## Consequences

- A test checks that low and high never fall as position grows, over a grid of staff, service times and loads up to 1.5 times capacity. It fails on Erlang C.
- Joseph's 8.3-minute MAE for the fixed M/M/c was measured with Erlang C at position 1. This variant has not been scored. Henry's `evaluate.py` can score it by changing the position-1 branch.
- The default predictor is still `naive` (interface doc), so the demo's waits don't depend on this decision.
- If Henry and Joseph choose another rule, the backend changes to match, and this file is superseded.
- Henry's `intelligence/baselines.py` and his decision file are his; this file doesn't edit them.

## AI use

Claude Code found the fault while building #51, proposed the Erlang B rule, and wrote the code, the tests and this file. Eric's check, drafted by Claude Code and not yet confirmed by Eric: I read this decision and the worked examples in the plan, and I agree the first in line should use Erlang B until Henry and Joseph decide otherwise.
