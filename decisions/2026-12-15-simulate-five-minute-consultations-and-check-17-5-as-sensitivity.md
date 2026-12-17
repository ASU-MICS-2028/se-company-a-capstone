---
title: The clinic simulation uses Obuasi's 5-minute consultations, and runs 17.5 minutes as a sensitivity check
date: 2026-12-15
status: accepted
deciders: Henry Kofi Brandoh, Joseph Etse
issue: "#9"
ai_used: yes
---

# The clinic simulation uses Obuasi's 5-minute consultations, and runs 17.5 minutes as a sensitivity check

**Accepted on 17 Dec** by Joseph Etse (Scrum Master), for the team: the code and documents on `main` follow it.

## Context

The [intelligence README](../intelligence/README.md) left an open question. The generator used 5 minutes per consultation (Obuasi study, proposal ref [6]). The backend's start-of-day default is 17.5 minutes (staff survey F9: 10 to 25 minutes, 3 staff). The model has to be trained on one of them.

The two numbers come with different clinics. Obuasi gives three numbers that fit together: about 475 patients a day, 5 doctors and 5 minutes each. With 17.5 minutes, 5 doctors can see at most about 154 patients in a 9-hour day, so 475 patients would never finish. The survey gives the consultation time only, from 3 staff, with no patient count.

## Decision

- The main simulation keeps **5 minutes** (with 475 patients and 5 doctors), because it is the only published set of numbers that fit together.
- **17.5 minutes is run as a sensitivity check**, with the patients cut to keep the same load: 475 × 5 ÷ 17.5 = 135.7 patients a day, and the spread set to half the mean (8.75 minutes), as in the main setting.
- The backend's 17.5-minute start-of-day default stays as it is. The simulation passes it to the models until the first consultation ends, as the backend does.

Result (simulated test days, [RESULTS.md](../intelligence/RESULTS.md)): the ranking of the methods is the same at 17.5 minutes. The served model's MAE goes from 11.8 to 16.0 minutes, and naive's from 34.2 to 28.0.

## Options we rejected

- **Use 17.5 minutes with 475 patients:** the queue never empties, so every wait is set by how long the day is, not by the queue.
- **Use 17.5 minutes for the main run:** it comes from 3 staff answers and no patient count, so we would have to make up the patient count too.
- **Average the two:** the result fits neither clinic.

## Consequences

- The paper must say the simulated clinic is Obuasi-sized, and that the 17.5-minute clinic was checked only as a sensitivity run.
- If the demo clinic has 17.5-minute consultations, the model should be retrained with the 17.5-minute setting before it is switched on.

## AI use

Claude Code proposed keeping the load the same, ran both settings and wrote this file.
