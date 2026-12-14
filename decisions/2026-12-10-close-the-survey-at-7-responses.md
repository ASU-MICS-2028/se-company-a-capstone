---
title: Close the survey at 7 responses; the problem rests on the literature and USSD on the literature and our design goal
date: 2026-12-10
status: accepted
deciders: Liza Aikins (Requirements and UX)
issue: "#29"
ai_used: yes
---

# Close the survey at 7 responses; the problem rests on the literature and USSD on the literature and our design goal

## Context

The [decision to stop at two interviews](2026-11-23-stop-interviews-use-survey-and-literature.md) kept the surveys running, with a target of 20 or more patient responses, at least 5 of them read aloud. The surveys ran 23–26 Nov 2026 as a Google Form shared in WhatsApp groups.

We got 7 responses: 3 patients, 3 OPD staff and 1 administrator ([findings](../docs/ux/research/findings.md#survey-results)). All 3 patients answered online, on their own smartphones, and were under 40. **None were read aloud**, so nobody with a button phone, no phone, or difficulty reading took part.

Milestone 2 is due 10 Dec. Requirements (#5), personas and flows (#6) were already built on these results, so reopening the survey would only change the evidence after the designs are done.

## Decision

We close the survey at 7 responses (it closed on 26 Nov; this records why we don't reopen it), and use each source only for what it can carry:

1. **The problem** (long waits, early arrival, records as a slow stage) rests on the published studies at Korle-Bu and Techiman. With n = 3 patients, the survey reports counts, never percentages, and doesn't confirm or contradict those studies. No study we found measures lost work, so that point rests on the interviews (F3) and survey question A2, and is stated as such.
2. **USSD for button phones** rests on the literature (the 2021 census figure that 4.9 million people aged 15 and over had no working smartphone) and on our design goal: Twɛn must work for patients like Adwoa ([button phones get everything smartphones get](2026-12-03-button-phones-get-everything-smartphones-get.md)). The survey can't support it either way, because it reached only smartphone users.
3. **Staff workflow and admin needs** (F9–F15: bottleneck, lead times, weekly outages, fixed priority rules, chits, desktop browser, three numbers) come from the survey, marked as signals from small numbers.

The final instruments are in [survey.md](../docs/ux/research/survey.md).

## Options we rejected

- **Reopen the survey and read it aloud to at least 5 patients.** This is the only way to reach button-phone users, but it can't be done before Milestone 2, and the designs already depend on the results.
- **Report the survey as if it were representative.** Percentages from 3 patients would mislead, and the sample leaves out exactly the people USSD is for.
- **Drop the survey results.** The staff answers changed real requirements (offline board, chits, desktop browser, consultation length for #9), so dropping them would lose evidence we have.

## Consequences

- The #29 plan's "done when" changes from "at least 20 responses" to 7 responses and this decision.
- `findings.md`, the personas and the paper's Methodology and Threats to validity must state the limit: a 7-response convenience sample, no read-aloud responses, no button-phone users.
- The usability tests (#30) are the next chance to reach a button-phone user. If one takes part, record it there.
- We tell the Product Owner (Dr. Adjepon-Yamoah) at the next class, because the target was in the plan. If he asks for more responses, we write a new decision that supersedes this one.

## AI use

Claude Code drafted this decision from `findings.md`, the earlier interview decision and Liza's instructions. Liza checked it against what the survey got.
