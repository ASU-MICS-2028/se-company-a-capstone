---
title: Check the wait-time models on real call-centre data (Anonymous Bank), and never commit that data
date: 2026-12-15
status: accepted
deciders: Henry Kofi Brandoh, Joseph Etse
issue: "#9"
ai_used: yes
---

# Check the wait-time models on real call-centre data (Anonymous Bank), and never commit that data

**Accepted on 17 Dec** by Joseph Etse (Scrum Master), for the team: the code and documents on `main` follow it.

## Context

Scoring the models only on days from our own generator is circular: the model learns what we wrote into the generator. The literature report lists open datasets with real arrival and service times. No Ghanaian or African raw OPD timestamps are openly available.

| Candidate | Why not, or why |
|---|---|
| MGH walk-in data (Kaggle) | Needs a Kaggle login, so not tried |
| NHAMCS ED public-use file (CDC) | Not downloaded. It has the wait, but no queue state (no count of people ahead, no staff count), so none of our methods can run on it |
| **Anonymous Bank call centre (Technion SEE Center)** | Every 1999 call with queue entry, service start and end, and the agent. Downloads with no login (about 11 MB). Free for use, if we notify the SEE team and acknowledge the source |

## Decision

- Use Anonymous Bank as the real-data check. Train on January to August 1999, calibrate on September and October, test on November and December.
- **Do not commit the data.** It holds customer ids and agents' first names. `intelligence/realdata.py fetch <folder>` downloads it into a folder outside the repo and checks its SHA-256.
- Acknowledge "Anonymous Bank call-centre data, Ilan Guedj and Avi Mandelbaum, Technion SEE Center" in the paper, and send the SEE team the short notice their terms ask for (owner: Henry, before the paper is submitted).
- Label it as non-health data everywhere: a phone queue with about 8 agents, where a wait is about a minute.

## Options we rejected

- **No real-data check:** the circularity objection would stand.
- **Ask Ghanaian authors for raw data:** takes weeks; we have days.
- **Kaggle MGH data:** needs an account; the brief for this work was open downloads only.

## Consequences

- The paper can say the ranking (learned model ahead, then M/M/c, then naive) held on real arrivals and service times, with a 25% MAE gain over naive.
- It cannot say anything about Ghanaian clinics from this data.
- CI does not run the real-data check (no data in CI). `evaluate.py` skips it unless `TWEN_BANK_DIR` is set.

## AI use

Claude Code checked which datasets download without a login, downloaded Anonymous Bank to a scratch folder, read its licence terms, wrote the loader and fetch script, and wrote this file.
