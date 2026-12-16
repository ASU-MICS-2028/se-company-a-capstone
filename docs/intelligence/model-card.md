# Model card: Twɛn wait-time range (`gbm`)

Issue [#9](https://github.com/ASU-MICS-2028/se-company-a-capstone/issues/9). Owner: Henry Kofi Brandoh. Version trained 15 Dec 2026. Every number here comes from [`intelligence/RESULTS.md`](../../intelligence/RESULTS.md), which says where each one was produced.

## What it does

- Answers the backend's one question through the [predictor port](../architecture/predictor-interface.md): *how long will this ticket wait?*
- Input: the port's `QueueSnapshot` (place in line, patients ahead who are here, doctors on duty, rolling mean consultation time, patients seen and tickets taken in the last hour, the clock).
- Output: a `WaitRange` in whole minutes, `method: "gbm"`. The range is meant to hold 80% of real waits (10th to 90th percentile, conformalised).
- Code: [`intelligence/learned.py`](../../intelligence/learned.py) (`LearnedPredictor`). Files: `intelligence/models/wait_gbm.joblib` and `wait_gbm.json`.
- Served by the backend by default since 17 Dec (`PREDICTOR=gbm`, PR #155), with the naive rule as the fallback if the model fails ([decision](../../decisions/2026-12-17-serve-the-learned-wait-model-by-default.md)). The range itself was chosen in the [15 Dec decision](../../decisions/2026-12-15-serve-a-conformal-gbm-10th-to-90th-percentile-range.md).

## Model

| Item | Value |
|---|---|
| Algorithm | scikit-learn 1.10.0 `HistGradientBoostingRegressor`, pinball (quantile) loss, one model each for the 10th, 50th and 90th percentile |
| Settings | up to 300 trees, learning rate 0.1, 31 leaves, at least 40 rows per leaf, early stopping on 10% of training rows, `random_state=0` |
| Inputs | 8 port features + 3 computed from them: naive minutes, naive minutes counting only patients here, M/M/c median |
| Range | 10th percentile − 3.12 min to 90th percentile + 3.12 min (offset from 50 calibration days), never below 0 |
| Speed | under 50 ms at p95 over 1,000 calls (test) |

## Data

- **Training: simulated only.** 150 simulated clinic days from [`intelligence/generator.py`](../../intelligence/generator.py), 50 more for calibration, 50 for test. No real patient data anywhere.
- The simulation is Obuasi-sized: about 475 tickets a day, 5 doctors scheduled, 5-minute mean consultations (proposal ref [6]).
- Effects added for this version, each marked `ASSUMPTION` in the code: 30% of tickets taken by phone before travelling (mean 60 min to reach the clinic), 15% of those never come, 8% priority moves, doctors start 07:30 to 08:30, one 30-minute break each between 11:30 and 13:30, 10% chance a doctor is absent, Mondays 20% busier.
- Calibrated to Korle-Bu (proposal ref [1]): 56.5% of simulated patients wait 120 min or more, against 56.4% reported. Mondays are worse (76.5% against 50.6%).
- **Real-data check:** Anonymous Bank call centre, Israel, 1999 (Technion SEE Center). Not health data. Used to test only; the served model is not trained on it. Not in the repo ([decision](../../decisions/2026-12-15-check-the-models-on-real-call-centre-data.md)).

## How well it works

Simulated test days (50 days, 23,602 patients):

| Method | MAE (min) | Within 15 min | Waited >15 min longer than told | Share inside 80% range | 80% range width (min) |
|---|---|---|---|---|---|
| naive (backend fallback) | 34.19 | 0.378 | 0.333 | n/a | n/a |
| M/M/c | 34.13 | 0.377 | 0.338 | 0.375 | 34.90 |
| **this model** | 11.76 | 0.777 | 0.137 | 0.797 | 33.82 |

Real call-centre test months (59,879 calls; waits about a minute, so the band is 1 min):

| Method | MAE (min) | Within 1 min | Waited >1 min longer than told | Share inside 80% range | 80% range width (min) |
|---|---|---|---|---|---|
| naive | 0.87 | 0.755 | 0.113 | n/a | n/a |
| M/M/c | 0.70 | 0.764 | 0.135 | 0.627 | 1.28 |
| this model (retrained on call-centre months) | 0.65 | 0.788 | 0.158 | 0.832 | 2.04 |

## Limits

- **Trained on our own simulation.** The 66% MAE gain over naive on simulated days is an upper bound. On the real call-centre queue the gain is 25%, which is in line with published studies. On the first, simpler simulation the model only beat naive because it learnt the generator's fixed 5-minute consultation (RESULTS.md, sensitivity notes).
- **Not validated on any Ghanaian clinic.** No open Ghanaian or African OPD timestamp data exists. The calibration target (Korle-Bu) is self-reported and covers the whole visit, not only the doctor queue.
- **Early-morning effect is wrong way round.** Korle-Bu's early arrivals wait longer; our first-hour patients wait less (21.5% wait 120 min or more against 66.5% later).
- **Phone joiners are the weak spot.** Error grows with the share who take a ticket from home (7.6 min MAE with none, 16.6 with 60%).
- **One clinic size.** Retrain before using it at a clinic with different consultation times (17.5-minute setting: MAE 16.0 min).
- **Patients' reactions are not modelled.** Telling people their wait changes when they come (Armony et al. 2009; Dong et al. 2019).
- **8.5% of simulated patients are called before their range starts.** A "come now" text timed from the low end would reach them late.
- **scikit-learn version is pinned.** The model file loads only under 1.10.0; `LearnedPredictor` refuses another version. `joblib.load` can run code, so only our own file is ever loaded.

## Ethics and privacy

- No personal data in training. The call-centre data holds customer ids and agents' first names, so it is downloaded outside the repo and never committed.
- The model sees queue counts and the clock, not who the patient is. Priority reasons never reach it.
