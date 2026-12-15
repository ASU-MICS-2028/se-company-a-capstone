# Wait-time results: every number and where it comes from

Issue [#9](https://github.com/ASU-MICS-2028/se-company-a-capstone/issues/9). Notes and tables for the paper team. **Not paper prose**: by course rule the students write the paper text.

## How to reproduce

```bash
cd intelligence
.venv/bin/pip install -r requirements.txt pytest ruff
python realdata.py fetch ~/twen-data/bank                      # once, about 11 MB, outside the repo
OMP_NUM_THREADS=2 TWEN_BANK_DIR=~/twen-data/bank/ python evaluate.py   # about 90 s on a laptop
python figures.py
```

- Every number below is in `results/results.json` (written by `evaluate.py`). The JSON path is given for each table.
- The run is deterministic: two runs on 15 Dec 2026 gave identical output (fixed seeds, fixed `random_state`).
- Run on scikit-learn 1.10.0, numpy 2.3.4, Python 3.14 (macOS). CI runs the tests on Python 3.12.
- Without `TWEN_BANK_DIR` the real-data check is skipped, and `results.json` keeps the `bank` numbers from the last run that had the data.

## What is simulated and what is real

| Part | Simulated or real | Source |
|---|---|---|
| Clinic days (arrivals, consultations, doctors, phone joiners, no-shows, breaks, priority moves) | Simulated | `generator.py`; every made-up number marked `ASSUMPTION` |
| Patients per day (475), doctors (5), consultation mean (5 min) | Published aggregates | Obuasi study, proposal ref [6] |
| Calibration targets (56.4% wait 120 min or more; Monday effect) | Published, self-reported | Korle-Bu, Elemoah et al. 2025 (proposal ref [1]) |
| Call-centre check | **Real**, not health data | Anonymous Bank, Israel, 1999 (Technion SEE Center) |

## Split

| Data | Train | Calibration (conformal offsets) | Test |
|---|---|---|---|
| Simulated | days with seeds 0 to 149 | seeds 150 to 199 | seeds 200 to 249 (50 days, Monday to Friday) |
| Call centre | Jan to Aug 1999 (240 days, 214,373 answered calls) | Sep to Oct (60 days, 52,126) | Nov to Dec (61 days, 59,879) |

Source: `results.json` → `seeds`, `bank.split`. Always split by day, never by patient.

## Generator calibration (100 days, seeds 0 to 99)

| Measure | Realistic generator (`base`) | First generator (`simple`) | Published |
|---|---|---|---|
| Tickets per day | 495.9 | 495.9 | 475 a day (Obuasi [6]); 495.9 because Mondays get 1.2 times |
| Mean wait to the doctor (min) | 151.0 | 93.3 | none for the doctor stage alone |
| Median wait (min) | 129.9 | 71.3 | Korle-Bu: median 16 min registration, 30 min lab [1] |
| Share waiting 120 min or more | 0.565 | 0.257 | 0.564 (Korle-Bu [1], whole visit, self-reported) |
| Same, Mondays | 0.765 | 0.492 | Monday predicts longer waits [1]; Jimma AOR 2.64 |
| Same, other days | 0.506 | 0.186 | |
| Same, ticket in the first hour (07:00 to 08:00) | 0.215 | 0.013 | Korle-Bu: early-morning arrival predicts **longer** waits |
| Same, later tickets | 0.665 | 0.326 | |

Source: `results.json` → `calibration.base`, `calibration.simple`.

Notes:

- The 120-minute share matches Korle-Bu by tuning the `ASSUMPTION` values, but Korle-Bu's figure is the whole visit, self-reported. Ours is only the wait for the doctor.
- The early-morning effect goes the **wrong way** in our simulation. Our first-hour patients are near the front of the line. Korle-Bu's early arrivals probably came before the doors opened (the proposal's 3 a.m. trader), which a ticket system started at 07:00 cannot time-stamp. Not fixed; listed as a limit.

## Main comparison: simulated test days (realistic generator, 23,602 patients)

Source: `results.json` → `scenarios["base (realistic, 5 min)"].scores`. Minutes. Point guess = the method's median (naive: its own rule; M/M/c: Erlang median).

| Method | MAE | Within 15 min | Under (waited longer than guess) | Under by >15 min | Over by >15 min | Pinball (25/50/75) | In 50% range | 50% width | In 80% range | 80% width | Seen before 80% range starts | Interval score (80%) |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| naive | 34.19 | 0.378 | 0.515 | 0.333 | 0.288 | 15.99 | 0.622 | 72.40 | n/a | n/a | n/a | n/a |
| mmc | 34.13 | 0.377 | 0.525 | 0.338 | 0.285 | 15.84 | 0.206 | 18.36 | 0.375 | 34.90 | 0.293 | 234.37 |
| gbm_point | 12.77 | 0.742 | 0.405 | 0.109 | 0.149 | n/a | n/a | n/a | n/a | n/a | n/a | n/a |
| gbm_quantile | 11.76 | 0.777 | 0.513 | 0.137 | 0.086 | 5.32 | 0.397 | 11.46 | 0.691 | 27.80 | 0.148 | 67.52 |
| **gbm_quantile_conformal** (served) | 11.76 | 0.777 | 0.513 | 0.137 | 0.086 | 5.29 | 0.501 | 14.50 | 0.797 | 33.82 | 0.085 | 65.81 |
| linear_quantile | 17.26 | 0.584 | 0.485 | 0.206 | 0.210 | 7.49 | 0.485 | 25.29 | 0.780 | 46.83 | 0.102 | 83.96 |
| linear_quantile_conformal | 17.26 | 0.584 | 0.485 | 0.206 | 0.210 | 7.48 | 0.503 | 26.16 | 0.830 | 51.90 | 0.073 | 83.88 |

Reading notes:

- naive "50% range" is the interface doc's ±25% band, not a percentile range, so its coverage has no target. It has no 80% range.
- Conformal offsets move the range ends only, so MAE and "within 15" are the same with and without them. Offsets for the served model: 1.56 min (50% range), 3.12 min (80% range), from `conformal_minutes.gbm_quantile`.
- "Seen before 80% range starts" is the share of patients called before the earliest time we gave them. For a "come now" text, those are the ones at risk of arriving late.
- M/M/c here uses the backend's accepted first-in-line rule (Erlang B, [decision](../decisions/2026-12-01-mmc-adapter-counts-everyone-ahead.md)). `baselines.py` still uses Erlang C for that one case; the two agree whenever anyone is ahead (test `test_mmc_arrays_match_the_port_adapter_when_anyone_is_ahead`).
- Relative to naive, GBM quantile cuts MAE by 66% on simulated days ((34.19 - 11.76) / 34.19). Treat this as an upper bound: the model learns the effects we wrote into the generator (see sensitivity, and the call-centre check).

### Error by place in line (same test days)

Source: `results.json` → `base_by_position`. MAE in minutes.

| Position | Patients | naive | mmc | gbm_quantile |
|---|---|---|---|---|
| 1 to 10 | 2,216 | 23.9 | 24.3 | 16.1 |
| 11 to 50 | 2,328 | 43.2 | 42.6 | 12.7 |
| 51 to 100 | 5,031 | 57.9 | 57.5 | 11.0 |
| 101 to 200 | 12,184 | 24.3 | 24.4 | 10.9 |
| 201 and more | 1,843 | 35.6 | 35.7 | 12.8 |

## Sensitivity: one assumption changed at a time

Source: `results.json` → `scenarios[<name>]`. Each row retrains the models on that setting's own training days. MAE in minutes. Linear quantile is only run on the base setting.

| Setting | Test patients | Mean wait | naive MAE | mmc MAE | gbm_point MAE | gbm_quantile_conformal MAE | GBM under by >15 | naive under by >15 | GBM in 80% range | GBM 80% width |
|---|---|---|---|---|---|---|---|---|---|---|
| base (realistic, 5 min) | 23,602 | 140.0 | 34.2 | 34.1 | 12.8 | 11.8 | 0.137 | 0.333 | 0.797 | 33.8 |
| simple (first generator) | 24,679 | 81.1 | 8.4 | 8.3 | 3.9 | 3.8 | 0.012 | 0.068 | 0.832 | 12.0 |
| 17.5 min consultations | 6,710 | 131.4 | 28.0 | 28.3 | 17.0 | 16.0 | 0.226 | 0.440 | 0.845 | 52.5 |
| no phone joiners | 24,679 | 152.2 | 35.4 | 35.5 | 7.7 | 7.6 | 0.079 | 0.504 | 0.829 | 26.4 |
| 60% phone joiners | 22,451 | 127.5 | 41.0 | 40.8 | 18.1 | 16.6 | 0.189 | 0.207 | 0.810 | 49.5 |
| 30% no-shows | 22,554 | 128.1 | 36.3 | 36.1 | 12.3 | 11.3 | 0.137 | 0.210 | 0.793 | 32.8 |
| no late start or break | 23,602 | 74.4 | 21.6 | 21.4 | 16.4 | 13.0 | 0.140 | 0.118 | 0.810 | 37.9 |
| no priority moves | 23,602 | 139.9 | 35.2 | 35.0 | 10.7 | 10.3 | 0.100 | 0.198 | 0.803 | 28.8 |

Notes:

- The ranking (GBM quantile best, naive and M/M/c tied) holds in every setting.
- `simple` reproduces the first evaluation: naive 8.4 and M/M/c 8.3, as in the old README. (The days are not the same ones: the generator now draws extra random numbers, and the old run rounded to whole minutes.)
- Even on `simple`, GBM halves the error (3.8 against 8.4). This is circularity, not skill. The generator's true consultation mean is a constant 5 min, and the backend's rolling mean of 20 consultations is noisy. Naive fed the true 5 min scores 3.50 MAE on the same test days, better than GBM. The model has learnt our constant. (One-off check run on 15 Dec 2026, not in `results.json`: `naive_quantiles` on the `simple` test days with `mean_service_minutes` set to 5.) The start-of-day default (17.5 min) is not the cause: those rows are 1.6% of test patients and 1.9% of GBM's gain.
- The 17.5-minute setting keeps the clinic's load the same (patients cut to 475 × 5 ÷ 17.5 = 135.7 a day). With 475 patients and 17.5 min the clinic cannot finish the day (5 doctors see at most about 154 in 9 hours), so that pair was not run. See the [consultation-time decision](../decisions/2026-12-15-simulate-five-minute-consultations-and-check-17-5-as-sensitivity.md).
- Doctors' late start and break are the biggest single effect on waits (mean wait 140.0 → 74.4 min without them) and on naive's underprediction (0.333 → 0.118).
- Phone joiners are what the backend sees least well: the GBM MAE goes from 7.6 (none) to 11.8 (30%) to 16.6 (60%).

## Real-data check: Anonymous Bank call centre (59,879 test calls)

Source: `results.json` → `bank`. Minutes. "Within 1 / by >1" use a 1-minute tolerance because calls wait about a minute (mean 1.11, median 0.33; 39.6% answered at once: `bank.mean_wait`, `bank.median_wait`, `bank.share_answered_at_once`).

| Method | MAE | Within 1 min | Under | Under by >1 min | Over by >1 min | Pinball (25/50/75) | In 50% range | 50% width | In 80% range | 80% width | Seen before 80% range starts | Interval score (80%) |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| naive | 0.87 | 0.755 | 0.273 | 0.113 | 0.132 | 0.39 | 0.142 | 0.66 | n/a | n/a | n/a | n/a |
| mmc | 0.70 | 0.764 | 0.355 | 0.135 | 0.101 | 0.32 | 0.497 | 0.65 | 0.627 | 1.28 | 0.161 | 4.12 |
| gbm_point | 0.71 | 0.775 | 0.304 | 0.124 | 0.100 | n/a | n/a | n/a | n/a | n/a | n/a | n/a |
| gbm_quantile | 0.65 | 0.788 | 0.398 | 0.158 | 0.054 | 0.29 | 0.641 | 0.97 | 0.832 | 2.04 | 0.065 | 3.28 |
| gbm_quantile_conformal | 0.65 | 0.788 | 0.398 | 0.158 | 0.054 | 0.29 | 0.641 | 0.97 | 0.832 | 2.04 | 0.065 | 3.28 |
| linear_quantile | 0.66 | 0.787 | 0.399 | 0.156 | 0.057 | 0.29 | 0.639 | 0.99 | 0.870 | 2.19 | 0.035 | 3.37 |
| linear_quantile_conformal | 0.66 | 0.787 | 0.399 | 0.156 | 0.057 | 0.29 | 0.639 | 0.99 | 0.870 | 2.19 | 0.035 | 3.37 |

Notes:

- On real arrivals and service times GBM quantile beats naive by 25% in MAE ((0.87 - 0.65) / 0.87) and M/M/c by 7% ((0.70 - 0.65) / 0.70). That is the size of gain the literature reports (Kuo et al. 2020, about 20% MSE; Ang et al. 2016, over 30% MSE against a rolling average), and far below the 66% on our own simulation.
- Linear quantile regression is almost as good here (0.66), as Curtis et al. 2018 found at a walk-in facility. So the model family matters less than the queue features.
- On this data M/M/c beats naive, the opposite of the clinic simulation, where they tie.
- The conformal offsets came out as 0 minutes, so conformal changes nothing: 39.6% of calls wait 0, and the calibration scores pile up at 0. The ranges already over-cover (0.641 against 0.5; 0.832 against 0.8).
- GBM underpredicts more often than M/M/c (0.398 against 0.355) but overpredicts by >1 min about half as often (0.054 against 0.101).
- Snapshot built from the call records (see `realdata.py`): staff on duty = distinct agents who answered a call in the 30 min before (a proxy; no rota in the data); bank priority customers ignored; callers who hung up count in the line but have no label.

## Served model

Source: `models/wait_gbm.json`.

| Item | Value |
|---|---|
| Method | GBM quantile (scikit-learn `HistGradientBoostingRegressor`, pinball loss), conformalised |
| Range served | 10th to 90th percentile, each end moved out by 3.12 min |
| Inputs | the port's 8 features, plus 3 computed from them (naive minutes, naive minutes counting only arrived patients, M/M/c median) |
| Simulated test MAE (median) | 11.76 min |
| Simulated test within 15 min | 0.777 |
| Simulated test share inside the range | 0.797 (target 0.8) |
| Simulated test mean range width | 33.82 min |
| Speed | p95 under 50 ms over 1,000 snapshots (test `test_served_model_meets_the_50_ms_budget`) |
| File size | 1.2 MB (`wait_gbm.joblib`) |

## Figures

All in `figures/`, PNG (300 dpi) and SVG, 3.33 in wide (one ACM column), greyscale with hatching.

| File | Shows | Data |
|---|---|---|
| `fig-accuracy-simulated` | MAE and share underpredicted by >15 min, all methods, simulated test days | `scenarios["base (realistic, 5 min)"]` |
| `fig-ranges-simulated` | Share inside the 50% and 80% ranges against mean width, with the target as a dashed line | same |
| `fig-sensitivity` | MAE of naive, M/M/c and the served model under each generator setting | `scenarios` |
| `fig-accuracy-call-centre` | MAE of all methods on the real call-centre test months | `bank.scores` |

## Literature behind the metrics (from the team's literature report; check each DOI before citing)

- Share underpredicted: Pak et al. 2021.
- Pinball loss: Koenker and Bassett 1978. Interval score: Gneiting and Raftery 2007. Conformal calibration: Romano et al. 2019.
- Queue estimates as model inputs: Ang et al. 2016. Similar gains across model families: Kuo et al. 2020. Elastic net beat boosting at a walk-in facility: Curtis et al. 2018. Quantile regression on queue features: Sun et al. 2012.
- Data source to acknowledge: Guedj and Mandelbaum, "Anonymous Bank" call-centre data, Technion SEE Center (the licence asks us to notify the SEE team; see the [data decision](../decisions/2026-12-15-check-the-models-on-real-call-centre-data.md)).
