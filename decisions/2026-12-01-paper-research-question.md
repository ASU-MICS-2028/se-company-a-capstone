---
title: The paper asks whether uncertainty-aware "come now" timing reduces waiting, and when the learned model stops helping
date: 2026-12-01
status: proposed
deciders: Micheal Boadi (paper, #13) makes the final call; Joseph Etse proposed the wording; Henry Kofi Brandoh (#9) runs the simulation
issue: "#13"
ai_used: yes
---

# The paper asks whether uncertainty-aware "come now" timing reduces waiting, and when the learned model stops helping

## Context

- The team poll (25 Nov) picked question 1: "Does a better wait prediction actually mean less waiting?" (3 votes; questions 2 and 4 had 1 each, question 3 none).
- Micheal's literature search (1 Dec) found close earlier work. Dogru et al. (2023) already notify patients when an appointment schedule is interrupted, so "notify patients dynamically" is not new on its own. Walker et al. (2022) found that wait-time models do not transfer between hospitals.
- The baselines work (#9, PR #72) shows that on our simulated days the naive rule is already accurate, and a corrected M/M/c matches it. A plain "does gradient boosting beat the baselines?" question may well answer "no".

## Decision

**Research question:** Does an uncertainty-aware "come now" policy, driven by a learned wait predictor, reduce time spent waiting at the clinic and missed turns compared with simpler policies, and under which clinic conditions does that advantage disappear?

**Part 1: notification policies.** On the same simulated days, compare when each policy sends the "come now" text:
- fixed: a set lead time for everyone;
- mean-based: the predicted wait minus the patient's travel band;
- uncertainty-aware: uses the predicted range and the travel band's spread, so a patient rarely misses a turn.

Each policy runs with the naive, M/M/c and learned predictors. Measure minutes waiting at the clinic, missed turns, and time the doctor sits idle.

**Part 2: when the learned model loses its edge.** Repeat Part 1 under changed conditions: a doctor absent, an arrival surge, longer and more varied consultations, and an outage. Report which conditions remove the learned model's advantage over the simple rules.

## Related work, and how we use it

The BibTeX is in [`paper/references.bib`](../paper/references.bib). Each entry was checked against the publisher or an index on 1 Dec.

| Key | Use in the paper |
|---|---|
| `dogru2023interruptions` | Closest earlier work for Part 1: patient notification under walk-ins, no-shows and variable service times |
| `walker2022edwait` | Motivates Part 2: wait-time models did not transfer between hospitals |
| `li2023outpatientwait` | Precedent for gradient boosting on outpatient waits |
| `chen2025unpunctuality` | Modelling uncertain arrival times; related work for missed turns |
| `bondavalli2010freshness` | Related work for the outbox: deciding whether a delayed message is still fresh enough to send |
| `haseeb2025fairordering` | Related work for merging offline and online tickets (#77) |

**Not used:**
- "An Architecture for Large-Scale Time-Aware Notification Delivery" (IEEE, 2026): no record found under that title. Leave it out unless someone finds a DOI.
- Chen, Hong et al. (2019), "Healthcare scheduling policies in a sequence-number based appointment system for outpatients' arrivals: Early, on time, or late?": the title exists, but the journal and findings were not confirmed. Check before citing; it would fit the recall rule.
- The "Tommy" system named in the literature notes is from the same group's follow-up (arXiv 2602.09148, Feb 2026), not the HotNets paper. Cite the follow-up if we describe Tommy.

## Options we rejected

- **Keep question 1 as worded:** it is close to Dogru et al., and if gradient boosting does not win there is little to report.
- **Make stale texts after an outage, or offline merge fairness, the main question:** both are real, but they turn the paper into a distributed-systems paper two weeks before the draft is due. They stay as design sections and related work.
- **Question 3 (travel time) on its own:** it is folded into Part 1 through the travel band.

## Consequences

- **Henry (#9):** the generator needs patients who wait at home, travel time per band with its spread, and the "come now" policies above. This is the "remote waiting" step his README already plans. Part 2 needs the four changed conditions as generator settings. The M/M/c fixes in #72 matter, because M/M/c is one of the predictors compared.
- **Micheal (#13):** the outline's method and evaluation sections follow Parts 1 and 2. Related work starts from the table above.
- **Eric and Kobina:** no change to the build. The travel band (already in contract v0.2) and the outbox are what the policies use.
- The status becomes "accepted" when Micheal agrees.

## AI use

Claude Code checked each reference from Micheal's search against the publisher or an index, drafted the research question from the poll, the search and the #72 results, and wrote this file and the BibTeX.
