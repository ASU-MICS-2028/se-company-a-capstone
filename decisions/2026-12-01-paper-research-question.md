---
title: The paper measures whether the offline staff board keeps the queue correct through outages; the wait-time comparison is a smaller, labelled part
date: 2026-12-01
status: accepted
deciders: Micheal Boadi (paper, #13) makes the final call; Joseph Etse proposed the question; Kobina Opei Jr. and Eric Sunu build what is measured; Henry Kofi Brandoh (#9) runs the analysis
issue: "#13"
ai_used: yes
---

# The paper measures whether the offline staff board keeps the queue correct through outages; the wait-time comparison is a smaller, labelled part

**Accepted on 17 Dec** by Joseph Etse (Scrum Master), for the team: the code and documents on `main` follow it.

## Context

- **First version (1 Dec).** The team poll (25 Nov) picked "Does a better wait prediction actually mean less waiting?". The first version of this decision sharpened that into "come now" notification policies, compared on simulated clinic days.
- **What changed (4–5 Dec).** Micheal raised that every result would rest on simulated data. We looked for real data to test on instead:
  - **No Ghanaian clinic publishes queue data.** The health centre we visited keeps paper folders. One computer is broken and the other is used only for NHIS claims ([F5](../docs/ux/research/findings.md)).
  - **The Guangzhou outpatient dataset** (Feng et al., 2023) has consultation start and payment times, but no arrival times. Waits can't be computed from it.
  - **The Rambam hospital dataset** (Technion SEELab) has entry and exit times per unit. Its data dictionary says it "does not acknowledge resolutions within the ED or within wards", so there is no time when a doctor first saw the patient.
- **What can be measured for real.** The offline staff board (#77, #78, #80) can be measured on our own running system: the real board, backend and database, with the network broken on purpose. The parallel availability figure (0.9989, #88) already depends on the board working, and staff face cuts every week ([F11](../docs/ux/research/findings.md)).

## Decision

**Main research questions:**
- **RQ1:** Through a network outage, does an offline-first staff board apply every staff action exactly once, and show staff every conflict with what happened in the cloud?
- **RQ2:** Which of its design rules are necessary? The rules tested are idempotency keys, "call this ticket" replay, `occurredAt`, and holding texts while the board is silent.
- **RQ3:** How long does it take to catch up after reconnecting, and how long are patients' texts held?

The method, hypotheses and pass criteria are in the [experiment plan](../docs/quality/offline-board-experiment.md) (#92). Every number comes from measurements on our system, with network conditions taken from MTN and Telecel traces we record ourselves.

**The intelligent component stays as a smaller section:** the naive, M/M/c and gradient-boosting predictors compared on simulated days (#9, #72). It is labelled as simulated throughout.
- The simulator's consultation times are checked against the 6,637 real Guangzhou consultations.
- Ablation A3 in the plan links the two parts: without `occurredAt`, consultation times come out wrong, and that corrupts the predictor's inputs.

## Related work, and how we use it

The BibTeX is in [`paper/references.bib`](../paper/references.bib). The first six were checked against the publisher or an index on 1 Dec, the last two on 5 Dec.

| Key | Use in the paper |
|---|---|
| `kleppmann2019localfirst` | Main related work for RQ1: local-first software, where the device keeps working and syncs later |
| `haseeb2025fairordering` | Related work for merging offline and online tickets |
| `bondavalli2010freshness` | Related work for holding texts (RQ3): deciding whether a delayed message is still fresh enough to send |
| `walker2022edwait` | Why we don't claim our predictor transfers: wait-time models did not transfer between hospitals |
| `li2023outpatientwait` | Precedent for gradient boosting on outpatient waits (intelligent component section) |
| `feng2023servicetime` | The real consultation times we check the simulator against |
| `dogru2023interruptions` | Patient notification under walk-ins and no-shows; background for "come now" texts |
| `chen2025unpunctuality` | Uncertain arrival times; background for the travel band |

**Not used:**
- "An Architecture for Large-Scale Time-Aware Notification Delivery" (IEEE, 2026): no record found under that title. Leave it out unless someone finds a DOI.
- Chen, Hong et al. (2019), "Healthcare scheduling policies in a sequence-number based appointment system for outpatients' arrivals: Early, on time, or late?": the title exists, but the journal and findings were not confirmed. Check before citing.
- The "Tommy" system named in the literature notes is from the same group's follow-up (arXiv 2602.09148, Feb 2026), not the HotNets paper. Cite the follow-up if we describe Tommy.

## Options we rejected

- **"Come now" notification policies on simulated days (this decision's first version):** every result would rest on simulated data, which is Micheal's objection. It is also close to Dogru et al. (2023).
- **Test the predictors on a real public dataset:** neither dataset we found records waits (see Context). Walk-in X-ray in the Rambam data gives total time in the unit, not the wait alone. It stays an optional extra if SEELab access is quick, not on the critical path.
- **A pilot at a real clinic to collect waits:** December demand is low ([F6](../docs/ux/research/findings.md)), consent and ethics approval take longer than the 13 days left, and the live pilot is out of scope.
- **Gradient boosting against the baselines as the main question:** on simulated days the naive rule is already accurate, and a corrected M/M/c matches it (#72). That is a likely "no" on data we generated ourselves.

## Consequences

- **The triad the lecturer asked for:**
  - **Software engineering:** the offline-first design and the experiment.
  - **Security and privacy:** idempotent replay, masked numbers on the device, and no patient data needed.
  - **AI:** the predictor section and ablation A3.
  - The AI part is now smaller than the brief's example ("build an AI model"), so the paper must state the link plainly.
- **Kobina:** the real HTTP client (#18) is now on the critical path, with the Playwright harness and the ablation settings.
- **Eric:** the fresh database per run and the event export. **Joseph** writes the oracle checks from the contract (moved off Eric in Sprint 4 planning), and the backend offline rules (#76).
- **Henry:** the analysis of the runs, plus the predictor section from #72. The "remote waiting" generator work and Part 2's generator settings from the first version are no longer needed.
- **Micheal:** method and results follow the experiment plan. Related work starts from the table above.
- The status becomes "accepted" when Micheal agrees.

## AI use

**1 Dec:** Claude Code checked each reference from Micheal's search against the publisher or an index, drafted the first question from the poll, the search and the #72 results, and wrote this file and the BibTeX.

**5 Dec:** Claude Code checked the Guangzhou and Rambam datasets for wait times, rewrote this decision around the offline board study, and added and checked two references. Joseph chose the new question.
